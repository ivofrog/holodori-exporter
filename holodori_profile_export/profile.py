from __future__ import annotations

import gzip
import json
from pathlib import Path

from . import free_chats, proto, schema
from .settings import atomic_write

CHAT_KEY = "userParkTalkFreePickResultDetailList"

_FIELDS: dict[str, list[tuple[str, type]]] = {
    "User": [("public_user_id", str)],
    "UserProfile": [("name", str), ("exp", int)],
    "UserCard": [
        ("card_id", str),
        ("exp", int),
        ("level_limit_break_count", int),
        ("potential_upgrade_count", int),
    ],
    "UserMusic": [("music_id", str)],
    "UserCharacter": [("character_id", str), ("exp", int)],
    "UserCharacterSkillTree": [
        ("character_id", str),
        ("released_skill_tree_node_group_ids", list),
        ("connected_skill_tree_node_group_ids", list),
        ("connected_skill_tree_node_card_ids", list),
    ],
    "UserPoster": [("poster_id", str)],
    "UserParkQuest": [("park_quest_id", str), ("clear_time", int)],
    "UserParkTreasure": [("park_treasure_ids", list)],
}

_USER_DATA: dict[str, tuple[str, bool]] = {
    "user": ("User", False),
    "user_profile": ("UserProfile", False),
    "user_card_list": ("UserCard", True),
    "user_music_list": ("UserMusic", True),
    "user_character_list": ("UserCharacter", True),
    "user_character_skill_tree_list": ("UserCharacterSkillTree", True),
    "user_poster_list": ("UserPoster", True),
    "user_park_quest_list": ("UserParkQuest", True),
    "user_park_treasure": ("UserParkTreasure", False),
}


def _camel(name: str) -> str:
    head, *rest = name.split("_")
    return head + "".join(w.title() for w in rest)


def _message(raw: dict[int, list], message: str) -> dict:
    out: dict = {}
    for name, kind in _FIELDS[message]:
        num = schema.field(message, name)
        if kind is list:
            out[_camel(name)] = [
                v.decode("utf-8", "replace")
                for v in proto.get_list(raw, num)
                if isinstance(v, (bytes, bytearray))
            ]
        elif kind is int:
            out[_camel(name)] = proto.get_int(raw, num)
        else:
            out[_camel(name)] = proto.get_str(raw, num)
    return out


def build(ud: dict[int, list], *, chats: list | None = None, include_chats: bool = True) -> dict:
    game: dict = {}
    for field, (message, repeated) in _USER_DATA.items():
        num = schema.field("UserData", field)
        if repeated:
            game[_camel(field)] = [
                _message(proto.decode(r), message) for r in proto.get_list(ud, num)
            ]
        else:
            raw = proto.get(ud, num)
            game[_camel(field)] = _message(
                proto.decode(raw) if isinstance(raw, (bytes, bytearray)) else {},
                message,
            )
    if include_chats:
        game[CHAT_KEY] = free_chats.current_area_rows(ud) if chats is None else chats

    payload: dict = {"kind": "profile"}
    if game["userProfile"]["name"]:
        payload["name"] = game["userProfile"]["name"]
    payload["userData"] = game
    return {"kind": "profile", "payload": payload, "version": ""}


def summary(obj: dict) -> dict:
    ud = obj["payload"]["userData"]
    return {
        "userName": ud["userProfile"]["name"],
        "publicUserId": ud["user"]["publicUserId"],
        "cards": len(ud["userCardList"]),
        "songs": len(ud["userMusicList"]),
        "holomems": len(ud["userCharacterList"]),
    }


def _destination(out_dir: str | Path, uid: str, *, full_scan: bool = False) -> Path:
    if not uid or uid in (".", "..") or "/" in uid or chr(92) in uid:
        raise ValueError("Invalid public user ID")
    suffix = ".free-chats.hdbest" if full_scan else ".hdbest"
    return Path(out_dir) / f"{uid}{suffix}"


def _read_chats(dest: Path, uid: str) -> list:
    try:
        old = json.loads(gzip.decompress(dest.read_bytes()))["payload"]["userData"]
        if old["user"]["publicUserId"] != uid:
            raise ValueError("Player ID does not match")
        if CHAT_KEY in old and not isinstance(old[CHAT_KEY], list):
            raise ValueError("Invalid Free Chat data")
        return old.get(CHAT_KEY, [])
    except FileNotFoundError:
        return []
    except (OSError, ValueError, KeyError, TypeError, EOFError) as exc:
        raise ValueError(f"Cannot verify the existing profile at {dest}. Use another folder.") from exc


def previous_chats(out_dir: str | Path, uid: str) -> list:
    # Only the full scan combines marks from the two files and local history.
    return (_read_chats(_destination(out_dir, uid), uid)
            + _read_chats(_destination(out_dir, uid, full_scan=True), uid))


def write(obj: dict, out_dir: str | Path = ".", *, region: str = "us", full_scan: bool = False) -> Path:
    name = summary(obj)["publicUserId"].strip() or "profile"
    dest = _destination(out_dir, name, full_scan=full_scan)
    if not full_scan:
        legacy = _read_chats(dest, name)
        if legacy:
            free_chats.preserve_legacy(region, name, legacy)
    atomic_write(dest, gzip.compress(
        json.dumps(obj, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ))
    return dest
