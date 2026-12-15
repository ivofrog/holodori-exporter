from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from . import export_profile
from .. import text
from ..client import GameClient


def run(
    client: GameClient,
    credential: str,
    out_dir: str,
    echo: Callable[[str], None] = print,
    hdbest: bool = True,
    scan_chats: bool = False,
) -> tuple[dict, Path | None]:
    if not (hdbest and scan_chats):
        echo(text.STATUS_CREDENTIAL_LOGIN)
    return export_profile(client, lambda: credential, out_dir, echo, hdbest, scan_chats)
