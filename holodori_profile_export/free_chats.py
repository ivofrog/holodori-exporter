"""Opt-in Park traversal for .hdbest. See holobuilder 4005510, tools/refresh/park_scan.py."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from collections.abc import Callable
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

from . import park_data, proto, settings
from .client import AUTH_LOGIN, MIG_MIGRATE, GameClient, GameError

SYSTEM = "rpc.api.System/GetSystemInfo"
HOME = "rpc.api.Home/Login"
PING = "rpc.api.MultiGame/ListPingServer"
ENTER = "rpc.api.Park/Enter"
EVENT = "rpc.api.Event/ListEventInfo"
REFRESH = "rpc.api.Park/Refresh"

PICKS, DETAILS = 103534744, 498625501
PARK, USER_TIME, USER = 227737460, 165033958, 342861366
QUEST, STEP, ACTION = 296076812, 228511112, 439898815
JST = timezone(timedelta(hours=9))
GAP = 5.0
Marks = dict[str, set[str]]


def _rows(data, field):
    for raw in proto.get_list(data, field):
        if not isinstance(raw, (bytes, bytearray)):
            raise GameError(f"Invalid Park record {field}")
        yield proto.decode(raw)


def _one(data, field):
    rows = list(_rows(data, field))
    if len(rows) != 1:
        raise GameError(f"Missing or ambiguous Park record {field}")
    return rows[0]


def _id(data, field):
    value = proto.get_str(data, field)
    if not value or "\ufffd" in value:
        raise GameError(f"Invalid Park identifier in field {field}")
    return value


def _number(data, field):
    value = proto.get(data, field, 0)
    if not isinstance(value, int):
        raise GameError("Invalid Park quest or login time")
    return value


def blocked_areas(ud: dict, park: park_data.ParkData) -> set[str]:
    starts = {_id(r, 2): _number(r, 3) for r in _rows(ud, QUEST)}
    cleared = {(_id(r, 2), _number(r, 3), _number(r, 4), proto.get_str(r, 5)): _number(r, 6)
               for r in _rows(ud, ACTION)}
    blocked = set()
    for row in _rows(ud, STEP):
        quest, group, step = _id(row, 2), _number(row, 3), _number(row, 4)
        start, finished = starts.get(quest), _number(row, 5)
        if start and finished >= start:
            continue
        for q, g, s, target, area in park.moves:
            if (q, g, s) != (quest, group, step):
                continue
            when = cleared.get((q, g, s, target))
            if not (when and start is not None and when >= start):
                blocked.add(area)
    return blocked


def _add_readers(marks: Marks, chat: str, row: dict) -> None:
    for raw in proto.get_list(row, 4):
        if not isinstance(raw, (bytes, bytearray)) or not raw:
            raise GameError("Invalid Free Chat read mark")
        marks.setdefault(chat, set()).add(raw.decode("utf-8"))


def current_area_rows(ud: dict) -> list[dict]:
    """Read the login snapshot alone, without visiting areas or adding saved history."""
    marks: Marks = {}
    # User/Get is area-scoped. When site metadata is available, also filter
    # by the actual area. A partial Home/Login capture may only carry details.
    sites = None
    if PARK in ud and PICKS in ud:
        area = proto.get_str(_one(ud, PARK), 3)
        if area:
            sites = {_id(p, 2) for p in _rows(ud, PICKS) if _id(p, 3) == area}
    for row in _rows(ud, DETAILS):
        if sites is not None and _id(row, 2) not in sites:
            continue
        _add_readers(marks, _id(row, 3), row)
    return export_rows(marks)


def observe(ud: dict, area: str, park: park_data.ParkData, marks: Marks) -> bool:
    """Match each detail to its picked site. Empty read lists are valid observations."""
    sites = {_id(p, 2) for p in _rows(ud, PICKS) if _id(p, 3) == area}
    seen = False
    for row in _rows(ud, DETAILS):
        site, chat = _id(row, 2), _id(row, 3)
        if site not in sites or park.chats.get(chat) != area:
            continue
        seen = True
        _add_readers(marks, chat, row)
    return seen


def merge_saved(marks: Marks, details: list) -> None:
    if not isinstance(details, list):
        raise ValueError("Invalid saved Free Chat list")
    for row in details:
        chat, read = row["parkTalkFreeId"], row["alreadyReadCharacterIds"]
        if (not isinstance(chat, str) or not chat or not isinstance(read, list)
                or not all(isinstance(c, str) and c for c in read)):
            raise ValueError("Invalid saved Free Chat marks")
        if read:
            marks.setdefault(chat, set()).update(read)


def export_rows(marks: Marks) -> list[dict]:
    return [{"parkTalkFreeId": chat, "alreadyReadCharacterIds": sorted(read)}
            for chat, read in sorted(marks.items()) if read]


def _history(region: str, uid: str) -> tuple[Path, Marks]:
    # Keep only chat/character IDs. Region + player determine the file.
    key = hashlib.sha256(f"{region}:{uid}".encode()).hexdigest()
    path = settings.path().parent / "free-chats" / f"{key}.json"
    marks: Marks = {}
    try:
        merge_saved(marks, json.loads(path.read_bytes()))
    except FileNotFoundError:
        pass
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise GameError(f"Cannot read saved Free Chats at {path}. No history replaced.") from exc
    return path, marks


def preserve_legacy(region: str, uid: str, details: list) -> None:
    """Keep existing marks before a standard export replaces an older profile."""
    with _scan_lock():
        path, marks = _history(region, uid)
        merge_saved(marks, details)
        settings.atomic_write(path, json.dumps(export_rows(marks)).encode())


def _windows_processes() -> bytes:
    """Names of every running program, straight from Windows. Needs no admin rights or other program."""
    import ctypes
    from ctypes import wintypes

    class Entry(ctypes.Structure):  # PROCESSENTRY32W
        _fields_ = [
            ("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
            ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
            ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", wintypes.LONG), ("dwFlags", wintypes.DWORD),
            ("szExeFile", wintypes.WCHAR * 260),
        ]

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
    k32.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    for fn in (k32.Process32FirstW, k32.Process32NextW):
        fn.argtypes = [wintypes.HANDLE, ctypes.POINTER(Entry)]
        fn.restype = wintypes.BOOL
    k32.CloseHandle.argtypes = [wintypes.HANDLE]

    snapshot = k32.CreateToolhelp32Snapshot(0x2, 0)  # TH32CS_SNAPPROCESS
    if snapshot in (None, ctypes.c_void_p(-1).value):
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        entry, names = Entry(), []
        entry.dwSize = ctypes.sizeof(Entry)
        more = k32.Process32FirstW(snapshot, ctypes.byref(entry))
        while more:
            names.append(entry.szExeFile)
            more = k32.Process32NextW(snapshot, ctypes.byref(entry))
        if ctypes.get_last_error() != 18:  # ERROR_NO_MORE_FILES = reached the end; anything else is a partial list
            raise ctypes.WinError(ctypes.get_last_error())
    finally:
        k32.CloseHandle(snapshot)
    return "\n".join(names).encode("utf-8", "replace")


def _processes() -> bytes:
    if sys.platform != "win32":
        return subprocess.run(
            ["ps", "-axww", "-o", "command="], capture_output=True, check=True, timeout=10
        ).stdout
    try:
        return _windows_processes()
    except OSError:
        # stdin has to be given: an app without a console may not have a usable one
        tasklist = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "tasklist.exe")
        return subprocess.run(
            [tasklist, "/FO", "CSV", "/NH"], stdin=subprocess.DEVNULL, capture_output=True, check=True, timeout=30,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        ).stdout


def check_closed() -> None:
    try:
        processes = _processes()
        if not processes.strip():
            raise OSError("empty process list")
    except (OSError, subprocess.SubprocessError) as exc:
        raise GameError(f"Cannot check whether hololive Dreams is closed on this computer. ({exc})") from exc
    if b"hololive-dreams.exe" in processes.lower():
        raise GameError("Close hololive Dreams on every device before exporting Free Chats.")


@contextmanager
def _scan_lock():
    # OS releases this lock even after a crash. There is no per-day quota.
    path = settings.path().parent / "park-scan.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a+b") as f:
        try:
            if sys.platform == "win32":
                import msvcrt
                f.seek(0)
                msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise GameError("Another Free Chat scan may be running. Wait for it to finish.") from exc
        yield


def game_day(hour: int, expected: int | None = None) -> int:
    now = datetime.fromtimestamp(time.time(), JST)
    start = now.replace(hour=hour, minute=0, second=0, microsecond=0)
    if now < start:
        start -= timedelta(days=1)
    stamp = int(start.timestamp() * 1000)
    if (expected is not None and expected != stamp) or start + timedelta(days=1) - now <= timedelta(minutes=10):
        raise GameError("Daily reset is near or the day changed. Open the game after reset, close it and retry.")
    return stamp


@dataclass
class _Guard:
    hour: int
    start: int
    moving: bool = False

    def __call__(self, method: str) -> None:
        # Runs after pacing, just before dispatch. A refused first move must
        # not trigger an unnecessary write in the recovery path.
        if method in (AUTH_LOGIN, MIG_MIGRATE, HOME, REFRESH):
            check_closed()
        game_day(self.hour, self.start)
        if method == REFRESH:
            self.moving = True


def _refresh(client: GameClient, area: str) -> dict:
    reply = client.call(REFRESH, proto.string_field(1, area), token=client.token)
    update = _one(_one(reply, 9999), 1)
    if PARK in update and _id(_one(update, PARK), 3) != area:
        raise GameError(f"The game did not confirm the requested area {area}.")
    return update


def _reason(exc: BaseException) -> str:
    if isinstance(exc, KeyboardInterrupt):
        return "Scan interrupted."
    return str(exc) or type(exc).__name__


def _visit(client: GameClient, park: park_data.ParkData, ud: dict, marks: Marks,
           echo: Callable[[str], None], guard: _Guard) -> None:
    original = _id(_one(ud, PARK), 3)
    if original not in park.areas:
        raise GameError("Unknown starting area. Cannot safely return there.")
    echo("Checking for quest conflicts…")
    blocked = blocked_areas(ud, park)
    if original in blocked:
        raise GameError(f"An open quest requires moving to {original}. Finish that step first.")
    targets = set(park.chats.values())
    skipped = blocked & targets
    verified = False
    problems = []
    if skipped:
        problems.append("Open quest requires " + ", ".join(sorted(skipped)) + ".")
        for area in sorted(skipped):
            echo(f"Skipping {area} because of an active quest.")
    observed = set()
    if original in targets:
        echo(f"Reading Free Chats in your starting area ({original})…")
    if observe(ud, original, park, marks):
        observed.add(original)

    for method, message in (
        (HOME, "Loading home screen data…"),
        (PING, "Checking multiplayer servers…"),
        (ENTER, "Entering the Park…"),
        (EVENT, "Loading current events…"),
    ):
        echo(message)
        client.call(method, token=client.token)

    try:
        for area in sorted(targets - skipped - {original}):
            echo(f"Checking Free Chats in {area}…")
            update = _refresh(client, area)
            if observe(update, area, park, marks):
                observed.add(area)
    except (Exception, KeyboardInterrupt) as exc:
        problems.append(f"Stopped at {area}. {_reason(exc)}")
    finally:
        if guard.moving:
            # Neither the time gate nor a failed response/log callback may
            # prevent recovery. Verify even when the return request timed out.
            client.before_request = None
            with suppress(Exception, KeyboardInterrupt):
                echo(f"Returning to {original}…")
            try:
                update = _refresh(client, original)
                if observe(update, original, park, marks):
                    observed.add(original)
            except (Exception, KeyboardInterrupt) as exc:
                problems.append(f"Return request failed. {_reason(exc)}")
            with suppress(Exception, KeyboardInterrupt):
                echo("Verifying your Park location…")
            try:
                after = client.user_get(client.token)
                actual = _id(_one(after, PARK), 3)
                if _id(_one(after, USER), 2) != _id(_one(ud, USER), 2):
                    raise GameError("The game returned a different player.")
                if actual != original:
                    raise GameError(f"Expected {original}, received {actual}.")
                if observe(after, original, park, marks):
                    observed.add(original)
            except (Exception, KeyboardInterrupt) as exc:
                problems.insert(0, f"Could not verify return to {original}. Check your location in the game. {_reason(exc)}")
            else:
                verified = True
                with suppress(Exception, KeyboardInterrupt):
                    echo(f"Verified return to {original}.")
    missing = targets - observed
    if missing:
        problems.append("No confirmed Free Chat data for " + ", ".join(sorted(missing)) + ".")
    if problems:
        if verified:
            problems.append(f"Verified return to {original}.")
        raise GameError(" ".join(problems))
    echo(f"Checked all {len(targets)} Free Chat areas.")


def scan(client: GameClient, get_credential: Callable[[], str], echo: Callable[[str], None],
         previous: Callable[[str], list]) -> tuple[dict, list]:
    """Run only for a requested .hdbest. Never produce a partial profile."""
    with _scan_lock():
        echo("Checking that the game is closed on this device…")
        check_closed()
        echo("Checking the daily reset time…")
        game_day(5)  # normal reset, before even the public startup calls
        client.request_gap = GAP
        echo("Connecting to the game server…")
        client.call(SYSTEM)
        echo("Checking the game data version…")
        client.ensure_master_version()
        echo("Checking the Free Chat map and quest rules…")
        park = park_data.load(client.master_version, client.lang, client.master_hashes, echo=echo)
        start = game_day(park.reset_hour)

        guard = _Guard(park.reset_hour, start)
        client.before_request = guard
        try:
            credential = get_credential()
            echo("Signing in…")
            token = client.auth_login(credential)
            echo("Loading your profile and Park location…")
            ud = client.user_get(token)
            echo("Checking today’s login…")
            last = _number(_one(ud, USER_TIME), 3) if USER_TIME in ud else 0
            if not start <= last <= int(time.time() * 1000) + 60_000:
                raise GameError("Open the game once today, then close it on every device and retry.")
            uid = _id(_one(ud, USER), 2)
            echo("Loading saved Free Chat progress…")
            path, marks = _history(client.region, uid)
            merge_saved(marks, previous(uid))
            try:
                _visit(client, park, ud, marks, echo, guard)
            except Exception as exc:
                # Partial observations can only add marks. A local write
                # failure must never obscure a failed return or verification.
                if marks:
                    try:
                        settings.atomic_write(path, json.dumps(export_rows(marks)).encode())
                    except OSError as save_error:
                        raise GameError(f"{exc} Also could not save local history. {save_error}") from exc
                raise
            rows = export_rows(marks)
            settings.atomic_write(path, json.dumps(rows).encode())
            return ud, rows
        finally:
            client.before_request = None
