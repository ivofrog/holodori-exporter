"""Shared profile export path for the three interactive sign-in methods."""
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from .. import free_chats, profile
from ..client import GameClient, GameError


def export_profile(client: GameClient, get_credential: Callable[[], str], out_dir: str,
                   echo: Callable[[str], None], hdbest: bool, scan_chats: bool) -> tuple[dict, Path | None]:
    chats = None
    if hdbest and scan_chats:
        try:
            ud, chats = free_chats.scan(
                client, get_credential, echo, lambda uid: profile.previous_chats(out_dir, uid)
            )
        except Exception as exc:
            raise GameError(f"Free Chat scan incomplete. No .hdbest was saved. {exc}") from exc
        echo("Saving your .hdbest profile…")
    else:
        ud = client.user_get(client.auth_login(get_credential()))
    obj = profile.build(ud, chats=chats, include_chats=hdbest)
    dest = profile.write(obj, out_dir, region=client.region, full_scan=scan_chats) if hdbest else None
    return obj, dest
