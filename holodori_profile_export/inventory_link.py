"""Make a HoshiDori "inventory update" link from the inventory file the exporter saved.

Opening the link shows every change for review in HoshiDori; nothing is saved until it's approved there.
The link contains the inventory itself, so it's made on this computer and nothing is sent anywhere.

Format "i1" = unpadded Base64URL of zlib-compressed JSON with short key names (HoshiDori's
inventory-links.md, "Compact format v1").
"""

from __future__ import annotations

import base64
import json
import zlib
from pathlib import Path

from . import hoshidori, text

INVENTORY_URL = "https://hoshidori.app/inventory"
PREFIX = "i1."
MAX_TOKEN = 8192  # HoshiDori's limit for the whole token

# HoshiDori's frozen ID lists for format i1 (its src/data/inventory-link-v1.json, copied 2026-12-15).
# An ID's position is its slot in the link, so never reorder, remove or add anything here, even when the
# game adds cards: IDs that aren't listed are written out under their full name instead.
FROZEN_CARDS: tuple[str, ...] = (
    "card-00001-3-nrml-0000-00", "card-00002-3-nrml-0001-00", "card-00004-3-nrml-0005-00", "card-00005-3-nrml-0006-00",
    "card-00006-3-nrml-0007-00", "card-00007-3-nrml-0008-00", "card-00010-3-nrml-0010-00", "card-00011-3-nrml-0011-00",
    "card-00012-3-nrml-0012-00", "card-00013-3-nrml-0002-00", "card-00014-3-nrml-0013-00", "card-00015-3-nrml-0003-00",
    "card-00016-3-nrml-0014-00", "card-00017-3-nrml-0015-00", "card-00018-3-nrml-0004-00", "card-00019-3-nrml-0016-00",
    "card-00021-3-nrml-0017-00", "card-00022-3-nrml-0018-00", "card-00023-3-nrml-0019-00", "card-00026-3-nrml-0021-00",
    "card-00027-3-nrml-0022-00", "card-00028-3-nrml-0023-00", "card-00030-3-nrml-0024-00", "card-00031-3-nrml-0025-00",
    "card-00032-3-nrml-0026-00", "card-00034-3-nrml-0027-00", "card-00035-3-nrml-0028-00", "card-00036-3-nrml-0029-00",
    "card-00037-3-nrml-0030-00", "card-00039-3-nrml-0032-00", "card-03001-3-nrml-0033-00", "card-03002-3-nrml-0034-00",
    "card-03003-3-nrml-0035-00", "card-03004-3-nrml-0036-00", "card-03005-3-nrml-0037-00", "card-03006-3-nrml-0038-00",
    "card-03007-3-nrml-0039-00", "card-03008-3-nrml-0040-00", "card-03009-3-nrml-0041-00", "card-04001-3-nrml-0042-00",
    "card-04002-3-nrml-0043-00", "card-04003-3-nrml-0044-00", "card-04007-3-nrml-0047-00", "card-04010-3-nrml-0049-00",
    "card-04012-3-nrml-0051-00", "card-04013-3-nrml-0052-00", "card-04014-3-nrml-0053-00", "card-04015-3-nrml-0054-00",
    "card-04016-3-nrml-0055-00", "card-04017-3-nrml-0056-00", "card-06002-3-nrml-0058-00", "card-06003-3-nrml-0059-00",
    "card-06004-3-nrml-0060-00", "card-06005-3-nrml-0061-00", "card-00001-4-cmmn-0000-00", "card-00002-4-cmmn-0000-00",
    "card-00004-4-cmmn-0000-00", "card-00005-4-cmmn-0000-00", "card-00006-4-cmmn-0000-00", "card-00007-4-cmmn-0000-00",
    "card-00010-4-cmmn-0000-00", "card-00011-4-cmmn-0000-00", "card-00012-4-cmmn-0000-00", "card-00013-4-cmmn-0000-00",
    "card-00014-4-cmmn-0000-00", "card-00015-4-cmmn-0000-00", "card-00016-4-cmmn-0000-00", "card-00017-4-cmmn-0000-00",
    "card-00018-4-cmmn-0000-00", "card-00019-4-cmmn-0000-00", "card-00021-4-cmmn-0000-00", "card-00022-4-cmmn-0000-00",
    "card-00023-4-cmmn-0000-00", "card-00026-4-cmmn-0000-00", "card-00027-4-cmmn-0000-00", "card-00028-4-cmmn-0000-00",
    "card-00030-4-cmmn-0000-00", "card-00031-4-cmmn-0000-00", "card-00032-4-cmmn-0000-00", "card-00034-4-cmmn-0000-00",
    "card-00035-4-cmmn-0000-00", "card-00036-4-cmmn-0000-00", "card-00037-4-cmmn-0000-00", "card-00039-4-cmmn-0000-00",
    "card-03001-4-cmmn-0000-00", "card-03002-4-cmmn-0000-00", "card-03003-4-cmmn-0000-00", "card-03004-4-cmmn-0000-00",
    "card-03005-4-cmmn-0000-00", "card-03006-4-cmmn-0000-00", "card-03007-4-cmmn-0000-00", "card-03008-4-cmmn-0000-00",
    "card-03009-4-cmmn-0000-00", "card-04001-4-cmmn-0000-00", "card-04002-4-cmmn-0000-00", "card-04003-4-cmmn-0000-00",
    "card-04007-4-cmmn-0000-00", "card-04010-4-cmmn-0000-00", "card-04012-4-cmmn-0000-00", "card-04013-4-cmmn-0000-00",
    "card-04014-4-cmmn-0000-00", "card-04015-4-cmmn-0000-00", "card-04016-4-cmmn-0000-00", "card-04017-4-cmmn-0000-00",
    "card-06002-4-cmmn-0000-00", "card-06003-4-cmmn-0000-00", "card-06004-4-cmmn-0000-00", "card-06005-4-cmmn-0000-00",
    "card-00001-5-uniq-0000-00", "card-00002-5-uniq-0001-00", "card-00002-5-uniq-0104-00", "card-00004-5-uniq-0005-00",
    "card-00004-5-uniq-0081-00", "card-00005-5-uniq-0006-00", "card-00006-5-uniq-0007-00", "card-00006-5-uniq-0074-00",
    "card-00007-5-uniq-0008-00", "card-00007-5-uniq-0096-00", "card-00010-5-uniq-0010-00", "card-00010-5-uniq-0069-00",
    "card-00011-5-uniq-0011-00", "card-00012-5-uniq-0012-00", "card-00012-5-uniq-0062-00", "card-00012-5-uniq-0126-00",
    "card-00013-5-uniq-0002-00", "card-00014-5-uniq-0013-00", "card-00014-5-uniq-0075-00", "card-00015-5-uniq-0003-00",
    "card-00015-5-uniq-0067-00", "card-00015-5-uniq-0120-00", "card-00016-5-uniq-0014-00", "card-00016-5-uniq-0076-00",
    "card-00017-5-uniq-0015-00", "card-00017-5-uniq-0077-00", "card-00018-5-uniq-0004-00", "card-00018-5-uniq-0068-00",
    "card-00019-5-uniq-0016-00", "card-00019-5-uniq-0108-00", "card-00021-5-uniq-0017-00", "card-00021-5-uniq-0064-00",
    "card-00022-5-uniq-0018-00", "card-00022-5-uniq-0063-00", "card-00023-5-uniq-0019-00", "card-00023-5-uniq-0085-00",
    "card-00026-5-uniq-0021-00", "card-00026-5-uniq-0065-00", "card-00027-5-uniq-0022-00", "card-00027-5-uniq-0092-00",
    "card-00028-5-uniq-0023-00", "card-00028-5-uniq-0070-00", "card-00028-5-uniq-0121-00", "card-00030-5-uniq-0024-00",
    "card-00030-5-uniq-0089-00", "card-00030-5-uniq-0125-00", "card-00031-5-uniq-0025-00", "card-00031-5-uniq-0105-00",
    "card-00032-5-uniq-0026-00", "card-00032-5-uniq-0093-00", "card-00034-5-uniq-0027-00", "card-00034-5-uniq-0090-00",
    "card-00034-5-uniq-0127-00", "card-00035-5-uniq-0028-00", "card-00035-5-uniq-0082-00", "card-00036-5-uniq-0029-00",
    "card-00036-5-uniq-0078-00", "card-00037-5-uniq-0030-00", "card-00037-5-uniq-0086-00", "card-00037-5-uniq-0124-00",
    "card-00039-5-uniq-0032-00", "card-03001-5-uniq-0033-00", "card-03001-5-uniq-0114-00", "card-03002-5-uniq-0034-00",
    "card-03002-5-uniq-0113-00", "card-03003-5-uniq-0035-00", "card-03003-5-uniq-0115-00", "card-03004-5-uniq-0036-00",
    "card-03004-5-uniq-0073-00", "card-03005-5-uniq-0037-00", "card-03005-5-uniq-0084-00", "card-03006-5-uniq-0038-00",
    "card-03006-5-uniq-0107-00", "card-03007-5-uniq-0039-00", "card-03007-5-uniq-0100-00", "card-03008-5-uniq-0040-00",
    "card-03008-5-uniq-0095-00", "card-03009-5-uniq-0041-00", "card-03009-5-uniq-0088-00", "card-04001-5-uniq-0042-00",
    "card-04001-5-uniq-0071-00", "card-04002-5-uniq-0043-00", "card-04003-5-uniq-0044-00", "card-04003-5-uniq-0072-00",
    "card-04003-5-uniq-0122-00", "card-04007-5-uniq-0047-00", "card-04007-5-uniq-0106-00", "card-04010-5-uniq-0049-00",
    "card-04012-5-uniq-0051-00", "card-04012-5-uniq-0087-00", "card-04012-5-uniq-0129-00", "card-04013-5-uniq-0052-00",
    "card-04013-5-uniq-0083-00", "card-04013-5-uniq-0123-00", "card-04014-5-uniq-0053-00", "card-04014-5-uniq-0094-00",
    "card-04015-5-uniq-0054-00", "card-04015-5-uniq-0099-00", "card-04016-5-uniq-0055-00", "card-04016-5-uniq-0079-00",
    "card-04017-5-uniq-0056-00", "card-04017-5-uniq-0080-00", "card-06002-5-uniq-0058-00", "card-06002-5-uniq-0066-00",
    "card-06003-5-uniq-0059-00", "card-06003-5-uniq-0091-00", "card-06003-5-uniq-0128-00", "card-06004-5-uniq-0060-00",
    "card-06004-5-uniq-0098-00", "card-06005-5-uniq-0061-00", "card-06005-5-uniq-0097-00",
)
FROZEN_RANKS: tuple[str, ...] = (
    "chr-00001", "chr-00002", "chr-00004", "chr-00005", "chr-00006", "chr-00007", "chr-00010", "chr-00011",
    "chr-00012", "chr-00013", "chr-00014", "chr-00015", "chr-00016", "chr-00017", "chr-00018", "chr-00019",
    "chr-00021", "chr-00022", "chr-00023", "chr-00026", "chr-00027", "chr-00028", "chr-00030", "chr-00031",
    "chr-00032", "chr-00034", "chr-00035", "chr-00036", "chr-00037", "chr-00039", "chr-03001", "chr-03002",
    "chr-03003", "chr-03004", "chr-03005", "chr-03006", "chr-03007", "chr-03008", "chr-03009", "chr-04001",
    "chr-04002", "chr-04003", "chr-04007", "chr-04010", "chr-04012", "chr-04013", "chr-04014", "chr-04015",
    "chr-04016", "chr-04017", "chr-06002", "chr-06003", "chr-06004", "chr-06005",
)
FROZEN_MATERIALS: tuple[str, ...] = (
    "item-skill_tree_allmember-1", "item-skill_tree_allmember-2", "item-skill_tree_card-1",
    "item-skill_tree_card-2", "item-skill_tree_content-1", "item-skill_tree_content-2",
    "item-skill_tree_leader-1", "item-skill_tree_leader-2", "item-skill_tree_leader-3",
)
SLOTS: dict[str, dict[str, int]] = {
    key: {item: i for i, item in enumerate(ids)}
    for key, ids in (("c", FROZEN_CARDS), ("r", FROZEN_RANKS), ("m", FROZEN_MATERIALS))
}

# The inventory file can name the summer cards by HoshiDori's old placeholder IDs; links need the real ones.
REAL_IDS = {placeholder: real for real, placeholder in hoshidori.SUMMER_PLACEHOLDERS.items()}


def _pack_map(values: dict[str, int], slots: dict[str, int]) -> list:
    """{id: value} -> [slots] or [slots, extra]."""
    listed: list = []
    extra: dict[str, int] = {}
    for key, value in values.items():
        pos = slots.get(key)
        if pos is None:
            extra[key] = value
            continue
        listed.extend([None] * (pos + 1 - len(listed)))
        listed[pos] = value
    return [listed, extra] if extra else [listed]


def _pack_card(card: dict) -> int:
    def flag(name: str) -> int:
        value = card.get(name)
        return 0 if value is None else 2 if value else 1

    bloom = card.get("bloom")
    return flag("owned") + 3 * flag("wishlist") + 9 * (0 if bloom is None else bloom + 1) + 63 * (card.get("level") or 0)


def encode(inventory: dict, memory_bonus: float | None = None) -> str:
    """Inventory ({version, cards, characterRanks, resources}) -> "i1...." token."""
    inner: dict = {}
    if inventory.get("version") is not None:
        inner["v"] = inventory["version"]
    if inventory.get("cards"):
        inner["c"] = _pack_map({k: _pack_card(v) for k, v in inventory["cards"].items()}, SLOTS["c"])
    if inventory.get("characterRanks"):
        inner["r"] = _pack_map(inventory["characterRanks"], SLOTS["r"])
    if inventory.get("resources"):
        inner["m"] = _pack_map(inventory["resources"], SLOTS["m"])
    # the memory bonus lives outside the inventory, as in the version 5 file
    obj = inner if memory_bonus is None else {"v": 5, "i": inner, "b": memory_bonus}
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    token = PREFIX + base64.urlsafe_b64encode(zlib.compress(raw, 9)).decode("ascii").rstrip("=")
    if len(token) > MAX_TOKEN:
        raise ValueError(text.HSDR_ERR_LINK_TOO_LONG)
    return token


def from_report(report: dict) -> str:
    """The link for an export (report = what hoshidori.export returned).

    A link only changes what it names, unlike Import JSON, so it carries just what the game knows.
    Custom cards, presets, defaults and the upgrade bonus are left out and stay as they are in HoshiDori.
    """
    saved = json.loads(Path(report["dest"]).read_text(encoding="utf-8"))
    inv = saved["inventory"]
    custom = set(report.get("customCards") or ())
    cards = {
        # not owned: send only that, so the review doesn't list made-up bloom and level changes
        REAL_IDS.get(k, k): {f: v[f] for f in ("owned", "bloom", "level") if f in v} if v.get("owned") else {"owned": False}
        for k, v in inv["cards"].items()
        if k not in custom
    }
    update = {"version": inv["version"], "cards": cards, "resources": inv["resources"]}
    if report.get("ranks"):  # ranks weren't read: don't send old ones from an imported inventory
        update["characterRanks"] = inv["characterRanks"]
    return f"{INVENTORY_URL}?{encode(update, saved.get('memoryBonusPercentage'))}"
