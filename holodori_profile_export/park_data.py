"""Small, version-matched subset of the public HolodoriDB master for Free Chats."""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from dataclasses import asdict, dataclass

from curl_cffi import requests

from . import park_snapshot, settings

# As in holobuilder's park_free_chat.build_catalogue and park_scan.build_moves.
_TABLES = ("Area", "Setting", "ParkQuestStepAction", "ParkTalkFree", "ParkTalk",
           "ParkTargetMapping", "ParkPosition", "Facility")
_AREA_MOVE = "PARK_ACTION_TYPE_AREA_MOVE"


@dataclass(frozen=True)
class ParkData:
    areas: list[str]
    chats: dict[str, str]  # readable chat -> area
    moves: list[list]  # [quest, group, step, target, area]
    reset_hour: int

    def __post_init__(self):
        if not (self.areas and self.chats and self.moves and 0 <= self.reset_hour < 24):
            raise ValueError("Missing Park data")
        if not all(isinstance(a, str) and a.startswith("area-") for a in self.areas):
            raise ValueError("Invalid area list")
        if not all(chat and area in self.areas for chat, area in self.chats.items()):
            raise ValueError("Unknown Free Chat area")
        for quest, group, step, target, area in self.moves:
            if not (quest and isinstance(group, int) and isinstance(step, int)
                    and target and area in self.areas):
                raise ValueError("Invalid Park quest movement")


def build(tables: dict) -> ParkData:
    def rows(name):
        return (row["data"] for row in tables[name])

    moves = []
    for row in rows("ParkQuestStepAction"):
        kind = row["type"]
        if not (isinstance(kind, int) or isinstance(kind, str) and "PARK_ACTION_TYPE_" in kind):
            raise ValueError("Unknown Park quest action")
        if kind == 2008 or kind == _AREA_MOVE or str(kind).endswith("_" + _AREA_MOVE):
            moves.append([row["parkQuestId"], row.get("stepGroupNumber", 0),
                          row.get("step", 0), row["parkTargetMappingId"], row["areaId"]])

    # Many entries are scenery. Only non-balloon conversations at a facility
    # (or inside it) are readable. Do not visit every area containing an NPC.
    positions = {r["id"]: r for r in rows("ParkPosition")}
    mappings = {r["id"]: r for r in rows("ParkTargetMapping")}
    facilities = {r["id"] for r in rows("Facility")}
    first = {}
    for line in rows("ParkTalk"):
        group = line["groupId"]
        if group not in first or line.get("number", 0) < first[group].get("number", 0):
            first[group] = line
    chats = {}
    for row in rows("ParkTalkFree"):
        mapping = mappings[row["parkTargetMappingId"]]
        group = mapping.get("parkTalkGroupId")
        if not group or first[group].get("isBalloon"):
            continue
        position = positions[mapping["parkPositionId"]]
        area = position["areaId"]
        if not position.get("facilityId") and area.replace("area-", "facility-", 1) not in facilities:
            raise ValueError(f"Cannot place Free Chat in {area}")
        chats[row["id"]] = area
    return ParkData(sorted(r["id"] for r in rows("Area")), chats, moves,
                    next(rows("Setting"))["resetTimingHour"])


def _download(version: str, language: str) -> ParkData:
    # Pin all files to one immutable revision, including the version check.
    repo = f"HolodoriDB/holodori-db-{language}-diff"
    with requests.Session(timeout=35, headers={"User-Agent": "holodori-profile-export"}) as s:
        def get(url):
            response = s.get(url)
            response.raise_for_status()
            return response

        rev = get(f"https://api.github.com/repos/{repo}/commits/main").json()["sha"]
        if not re.fullmatch("[0-9a-f]{40}", rev):
            raise ValueError("Invalid Park data revision")
        base = f"https://raw.githubusercontent.com/{repo}/{rev}"
        if get(f"{base}/version.txt").text.strip() != version:
            raise ValueError("The public Park data does not match the game yet. Try again later.")
        return build({name: get(f"{base}/{name}.json").json() for name in _TABLES})


def load(version: str, language: str, manifest: dict[str, str], *,
         echo: Callable[[str], None] | None = None) -> ParkData:
    if not version:
        raise RuntimeError("The server did not supply a master version.")
    hashes = {name: manifest.get(name) for name in _TABLES}
    if not all(hashes.values()):
        raise RuntimeError("The server did not identify all required Park tables.")
    if hashes == park_snapshot.HASHES:
        chats = {cid: area for area, ids in park_snapshot.CHATS.items() for cid in ids}
        return ParkData(park_snapshot.AREAS, chats, park_snapshot.MOVES, park_snapshot.RESET_HOUR)
    path = settings.path().parent / f"park-{language}.json"
    try:
        data = json.loads(path.read_bytes())
        if (data["hashes"] == hashes and
                hashlib.sha256(data["payload"].encode()).hexdigest() == data["sha256"]):
            return ParkData(**json.loads(data["payload"]))
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    if echo:
        echo("Updating the Free Chat map and quest rules…")
    try:
        park = _download(version, language)
    except Exception as exc:
        raise RuntimeError(f"Could not verify Park areas and quests. {exc} You can still export with Free Chats off.") from exc
    payload = json.dumps(asdict(park), separators=(",", ":"))
    entry = {"hashes": hashes, "payload": payload, "sha256": hashlib.sha256(payload.encode()).hexdigest()}
    settings.atomic_write(path, json.dumps(entry).encode())
    return park
