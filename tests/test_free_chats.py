"""Offline integration tests. No game credentials, socket, or real app settings."""
from __future__ import annotations

import gzip
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

from holodori_profile_export import client, park_data, park_snapshot, profile, schema, settings
from holodori_profile_export import free_chats as fc
from holodori_profile_export.proto import decode, get_str, string_field as s, varint_field as n
from holodori_profile_export.sources import credential, steam, transfer

NOW = 1800000000  # comfortably outside the reset window
START = "area-a01"
INSIDE = "area-a01-multiplay"
OTHER = "area-a03"
RESTAURANT = "area-a01-restaurant"
CHAT = {area: ids[0] for area, ids in park_snapshot.CHATS.items()}
MOVE = park_snapshot.MOVES[0]
FIELDS = {("MasterGetResponse", "version"): 1, ("UserGetResponse", "user_data"): 1,
          ("UserData", "user"): fc.USER, ("User", "public_user_id"): 2,
          ("UserData", "user_profile"): 100, ("UserProfile", "name"): 1}


def pick(area, *read, site="site", chat=None):
    detail = s(2, site) + s(3, chat or CHAT[area]) + b"".join(s(4, ch) for ch in read)
    return s(fc.PICKS, s(2, site) + s(3, area)) + s(fc.DETAILS, detail)


def quest(area=START, start=120, action_clear=0, step_clear=0, current=1):
    q, g, step, target, _ = next(m for m in park_snapshot.MOVES if m[-1] == area)
    return (s(fc.QUEST, s(2, q) + n(3, start))
            + s(fc.STEP, s(2, q) + n(3, g) + n(4, current) + n(5, step_clear))
            + s(fc.ACTION, s(2, q) + n(3, g) + n(4, step) + s(5, target) + n(6, action_clear)))


class Server:
    def __init__(self):
        self.now = NOW
        self.uid = "player"
        self.area = START
        self.last = int(NOW * 1000) - 60000
        self.quests = b""
        self.calls = []
        self.times = []
        self.fail = {}
        self.bad_reply = {}
        self.read = {area: [area + "-reader"] for area in CHAT}
        self.verify_area = None
        self.verify_id = None
        self.get_count = 0
        self.version = "unrelated-update"
        self.hashes = dict(park_snapshot.HASHES)

    def advance(self, seconds):
        self.now += seconds

    def post(self, url, headers, data):
        method = url.rsplit("/", 2)[-2] + "/" + url.rsplit("/", 1)[-1]
        if method == fc.REFRESH:
            area = get_str(decode(data[5:]), 1)
            self.area = area  # movement precedes any network failure
            label = area
        else:
            label = method
        self.calls.append(label)
        self.times.append(self.now)
        if label in self.fail:
            raise self.fail[label]
        body = b""
        if method == client.MASTER_GET:
            body = s(1, self.version) + b"".join(s(2, s(1, k) + s(2, h)) for k, h in self.hashes.items())
        elif method == client.AUTH_LOGIN:
            body = s(1, "test-token")
        elif method == client.USER_GET:
            self.get_count += 1
            area, uid = self.area, self.uid
            if self.get_count > 1:
                area = self.verify_area or area
                uid = self.verify_id or uid
            ud = s(fc.USER, s(2, uid)) + s(100, s(1, "Test")) + s(fc.PARK, s(3, area))
            ud += s(fc.USER_TIME, n(3, self.last)) + self.quests
            if area in CHAT:
                ud += pick(area, *self.read[area])
            body = s(1, ud)
        elif method == fc.REFRESH:
            ud = s(fc.PARK, s(3, area))
            if area in CHAT:
                ud += pick(area, *self.read[area])
            body = s(9999, s(1, ud))
        return SimpleNamespace(status_code=200, headers={"content-type": "application/grpc+proto-enc"},
                               content=b"frame" + self.bad_reply.get(label, body))


class OfflineScan(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.server = srv = Server()
        self.dest = self.root / "player.free-chats.hdbest"
        self.logs = []
        def mock(owner, name, **kw):
            p = patch.object(owner, name, **kw)
            self.addCleanup(p.stop)
            return p.start()
        mock(settings, "path", return_value=self.root / "settings.json")
        mock(client, "time", new=SimpleNamespace(monotonic=lambda: srv.now, sleep=srv.advance))
        mock(fc, "time", new=SimpleNamespace(time=lambda: srv.now))
        self.process = mock(fc.subprocess, "run", return_value=SimpleNamespace(stdout=b"app"))
        mock(client.requests, "Session", return_value=Mock(post=srv.post))
        mock(client.catalog, "appver", return_value={"version_name": "test"})
        mock(client.api, "encrypt", side_effect=lambda b: b)
        mock(client.api, "decode_response", side_effect=lambda b: b[5:])
        mock(schema, "field", side_effect=lambda m, f: FIELDS.get((m, f), 777))
        self.download = mock(park_data, "_download", side_effect=ValueError("data not current"))

    def run_export(self, **kwargs):
        with client.GameClient() as c:
            return credential.run(c, "fake", self.root, self.logs.append, scan_chats=True, **kwargs)

    def test_progress_matches_each_paced_request(self):
        # Check which status is on screen at dispatch, not just the final log.
        statuses = []
        with client.GameClient() as c:
            def post(*args, **kwargs):
                statuses.append(self.logs[-1])
                return self.server.post(*args, **kwargs)

            c.session.post = post
            credential.run(c, "fake", self.root, self.logs.append, scan_chats=True)
        self.assertEqual(statuses, [
            "Connecting to the game server…",
            "Checking the game data version…",
            "Signing in…",
            "Loading your profile and Park location…",
            "Loading home screen data…",
            "Checking multiplayer servers…",
            "Entering the Park…",
            "Loading current events…",
            f"Checking Free Chats in {INSIDE}…",
            f"Checking Free Chats in {RESTAURANT}…",
            f"Checking Free Chats in {OTHER}…",
            f"Returning to {START}…",
            "Verifying your Park location…",
        ])
        self.assertEqual(self.logs[-3:], [
            f"Verified return to {START}.",
            "Checked all 4 Free Chat areas.",
            "Saving your .hdbest profile…",
        ])
        self.assertNotIn("Updating the Free Chat map and quest rules…", self.logs)

    def test_broken_progress_output_cannot_prevent_recovery(self):
        def echo(message):
            if message.startswith(("Returning", "Verifying", "Verified")):
                raise BrokenPipeError()
            self.logs.append(message)

        self.server.fail[RESTAURANT] = TimeoutError("lost connection")
        with client.GameClient() as c, self.assertRaisesRegex(client.GameError, "lost connection.*Verified return"):
            credential.run(c, "fake", self.root, echo, scan_chats=True)
        self.assertEqual(self.server.calls[-2:], [START, client.USER_GET])
        self.assertNotIn("Saving your .hdbest profile…", self.logs)

    def test_scan_order_pacing_and_repeat_same_day(self):
        srv = self.server
        srv.read[INSIDE] = ["c", "a", "c"]
        srv.read[OTHER] = []
        obj, path = self.run_export()
        self.assertEqual(srv.calls, [fc.SYSTEM, client.MASTER_GET, client.AUTH_LOGIN, client.USER_GET,
                                     fc.HOME, fc.PING, fc.ENTER, fc.EVENT, INSIDE, RESTAURANT,
                                     OTHER, START, client.USER_GET])
        self.assertTrue(all(b-a >= 5 for a,b in zip(srv.times, srv.times[1:])))
        self.assertEqual(path, self.dest)
        self.assertEqual(json.loads(gzip.decompress(path.read_bytes())), obj)
        self.assertEqual(obj["payload"]["name"], "Test")
        self.assertEqual(len(obj["payload"]["userData"][profile.CHAT_KEY]), 3)
        srv.read[INSIDE] = ["b"]
        srv.read[START] = []
        srv.read[OTHER] = ["new"]
        self.run_export()
        rows = profile.previous_chats(self.root, srv.uid)
        by_chat = {d["parkTalkFreeId"]: d["alreadyReadCharacterIds"] for d in rows}
        self.assertEqual(by_chat[CHAT[INSIDE]], ["a","b","c"])
        self.assertEqual(len(by_chat), 4)
        self.download.assert_not_called()

    def test_default_includes_only_current_area_and_preserves_full_export(self):
        self.run_export()
        before = self.dest.read_bytes()
        self.server.calls.clear()
        self.server.read[START] = ["new-reader"]
        with client.GameClient() as c:
            obj, path = credential.run(c, "fake", self.root, self.logs.append)
        self.assertEqual(obj["payload"]["userData"][profile.CHAT_KEY], [
            {"parkTalkFreeId": CHAT[START], "alreadyReadCharacterIds": ["new-reader"]}])
        self.assertEqual(path, self.root / "player.hdbest")
        self.assertEqual(json.loads(gzip.decompress(path.read_bytes())), obj)
        self.assertEqual(self.dest.read_bytes(), before)
        self.assertEqual(self.server.calls, [client.AUTH_LOGIN, client.MASTER_GET, client.USER_GET])

    def test_current_area_matches_sites_and_merges_only_read_characters(self):
        data = (s(fc.PARK, s(3, START)) + pick(START, "b", "a") + pick(START, "a", "c")
                + pick(OTHER, "other", site="elsewhere") + pick(START, chat="unread"))
        self.assertEqual(fc.current_area_rows(decode(data)), [
            {"parkTalkFreeId": CHAT[START], "alreadyReadCharacterIds": ["a", "b", "c"]}])

    def test_current_area_works_with_details_alone(self):
        partial = s(fc.DETAILS, s(3, "recent") + s(4, "reader"))
        self.assertEqual(fc.current_area_rows(decode(partial)), [
            {"parkTalkFreeId": "recent", "alreadyReadCharacterIds": ["reader"]}])

    def test_default_does_not_fill_unread_area_from_last_export(self):
        with client.GameClient() as c:
            credential.run(c, "fake", self.root, self.logs.append)
        self.server.area = OTHER
        self.server.read[OTHER] = []
        with client.GameClient() as c:
            obj, path = credential.run(c, "fake", self.root, self.logs.append)
        self.assertEqual(obj["payload"]["userData"][profile.CHAT_KEY], [])
        self.assertEqual(path.name, "player.hdbest")
        self.assertFalse(self.dest.exists())
        self.assertNotIn(fc.HOME, self.server.calls)
        self.assertIn(CHAT[START], fc._history("us", "player")[1])

    def test_plain_export_preserves_legacy_marks_for_next_scan(self):
        old = profile.build(decode(s(fc.USER, s(2, "player"))), chats=[
            {"parkTalkFreeId": "legacy", "alreadyReadCharacterIds": ["first"]}])
        plain = self.root / "player.hdbest"
        plain.write_bytes(gzip.compress(json.dumps(old).encode()))
        with client.GameClient() as c:
            _, path = credential.run(c, "fake", self.root, self.logs.append)
        self.assertEqual(path, plain)
        self.assertEqual(json.loads(gzip.decompress(plain.read_bytes()))["payload"]["userData"][profile.CHAT_KEY],
                         [{"parkTalkFreeId": CHAT[START], "alreadyReadCharacterIds": self.server.read[START]}])
        self.assertFalse(self.dest.exists())
        before = plain.read_bytes()
        obj, scanned = self.run_export()
        self.assertEqual(scanned, self.dest)
        self.assertIn("legacy", str(obj["payload"]["userData"][profile.CHAT_KEY]))
        self.assertEqual(plain.read_bytes(), before)
        self.assertEqual(set(self.root.glob("*.hdbest")), {plain, self.dest})

    def test_verified_scan_with_no_read_marks_still_uses_scan_filename(self):
        self.server.read = {area: [] for area in CHAT}
        obj, path = self.run_export()
        self.assertEqual(path, self.dest)
        self.assertEqual(obj["payload"]["userData"][profile.CHAT_KEY], [])

    def test_hoshidori_only_never_scans(self):
        obj, dest = self.run_export(hdbest=False)
        self.assertNotIn(profile.CHAT_KEY, obj["payload"]["userData"])
        self.assertIsNone(dest)
        self.assertNotIn(fc.SYSTEM, self.server.calls)
        self.assertFalse(self.dest.exists())
        self.process.assert_not_called()

    def test_steam_and_transfer_can_scan(self):
        with client.GameClient() as c, patch.object(steam, "read_credential", return_value="fake"):
            steam.run(c, self.root, self.logs.append, scan_chats=True)
        with client.GameClient() as c:
            c.migration_prepare_password = Mock(return_value={"public_user_id":"player","one_time_token":"test"})
            c.migration_migrate = Mock(return_value=("fake", None))
            transfer.run(c, "fake", "fake", self.root, self.logs.append, scan_chats=True)
        self.assertEqual(self.server.calls.count(fc.HOME), 2)
        self.assertEqual(self.server.calls.count(START), 2)

    def test_timeout_after_move_restores_and_preserves_prior_export(self):
        self.run_export()
        before = self.dest.read_bytes()
        self.server.fail[RESTAURANT] = TimeoutError("lost connection")
        self.server.read[INSIDE] = ["partial"]
        with self.assertRaisesRegex(client.GameError, "incomplete.*lost connection"):
            self.run_export()
        self.assertEqual(self.dest.read_bytes(), before)
        self.assertEqual(self.server.calls[-2:], [START, client.USER_GET])
        self.assertEqual(self.server.area, START)
        self.server.fail.clear()
        self.server.read[INSIDE] = []
        self.assertIn("partial", str(self.run_export()[0]))

    def test_verification_after_return_timeout_and_combined_errors(self):
        self.server.fail[START] = TimeoutError("lost return")
        self.server.fail[OTHER] = RuntimeError("first error")
        self.server.verify_area = INSIDE
        with self.assertRaisesRegex(client.GameError, "Could not verify.*first error.*lost return"):
            self.run_export()
        self.assertEqual(self.server.calls[-1], client.USER_GET)
        self.assertFalse(self.dest.exists())

    def test_mismatched_player_fails_verification(self):
        self.server.verify_id = "stranger"
        with self.assertRaisesRegex(client.GameError, "Could not verify"):
            self.run_export()
        self.assertFalse(self.dest.exists())

    def test_empty_and_wrong_area_replies_do_not_publish(self):
        for reply in (b"", s(9999, s(1, pick(OTHER, "wrong"))), s(9999, s(1, b"")), b"\x0a\x03x"):
            self.server.bad_reply[INSIDE] = reply
            with self.assertRaisesRegex(client.GameError, "incomplete"):
                self.run_export()
            self.assertEqual(self.server.calls[-2:], [START, client.USER_GET])
            self.assertFalse(self.dest.exists())

    def test_original_without_chats_is_still_restored(self):
        self.server.area = "area-a02-game"
        self.run_export()
        self.assertEqual(self.server.calls[-3:], [OTHER, "area-a02-game", client.USER_GET])

    def test_conflict_on_return_blocks_all_writes(self):
        self.server.quests = quest(action_clear=50, step_clear=50)
        with self.assertRaisesRegex(client.GameError, "open quest"):
            self.run_export()
        self.assertNotIn(fc.HOME, self.server.calls)

    def test_conflict_skipped_and_reported(self):
        self.server.area = OTHER
        self.server.quests = quest()
        with self.assertRaisesRegex(client.GameError, "Open quest requires area-a01"):
            self.run_export()
        self.assertNotIn(START, self.server.calls)
        self.assertIn(f"Skipping {START} because of an active quest.", self.logs)
        self.assertEqual(self.server.calls[-2:], [OTHER, client.USER_GET])
        self.assertFalse(self.dest.exists())

    def test_quest_current_run_and_step(self):
        park = park_data.load("new", "eng", park_snapshot.HASHES)
        for data in (quest(action_clear=120), quest(step_clear=121), quest(current=2)):
            self.assertEqual(fc.blocked_areas(decode(data), park), set())
        self.assertEqual(fc.blocked_areas(decode(quest(action_clear=119)), park), {START})

    def test_prior_login_required(self):
        self.server.last = 0
        with self.assertRaisesRegex(client.GameError, "Open the game once"):
            self.run_export()
        self.assertNotIn(fc.HOME, self.server.calls)

    def test_running_game_unknown_state_and_overlapping_scan(self):
        for processes in (b"C:/Games/hololive-Dreams.exe", b""):
            self.process.return_value.stdout = processes
            with self.assertRaises(client.GameError):
                self.run_export()
        with fc._scan_lock(), self.assertRaisesRegex(client.GameError, "Another Free Chat"):
            self.run_export()
        self.assertEqual(self.server.calls, [])

    def test_reset_exclusion_and_reset_during_scan(self):
        tomorrow = fc.game_day(5)/1000 + 86400
        self.server.now = tomorrow - 500
        with self.assertRaisesRegex(client.GameError, "reset"):
            self.run_export()
        self.assertEqual(self.server.calls, [])
        self.server.now = tomorrow - 644
        with self.assertRaisesRegex(client.GameError, "reset"):
            self.run_export()
        self.assertEqual(self.server.calls[-3:], [INSIDE, START, client.USER_GET])

    def test_reset_before_first_move_never_sends_a_return_write(self):
        self.server.now = fc.game_day(5)/1000 + 86400 - 639
        with self.assertRaisesRegex(client.GameError, "reset"):
            self.run_export()
        self.assertEqual(self.server.calls[-1], fc.EVENT)
        self.assertFalse(self.dest.exists())

    def test_missing_site_and_background_are_not_observations(self):
        park = park_data.load("base", "eng", park_snapshot.HASHES)
        wrong_site = s(fc.PICKS, s(2, "x") + s(3, INSIDE))
        wrong_site += s(fc.DETAILS, s(2, "y") + s(3, CHAT[INSIDE]) + s(4, "c"))
        marks = {}
        self.assertFalse(fc.observe(decode(wrong_site), INSIDE, park, marks))
        self.assertFalse(fc.observe(decode(pick(INSIDE, "c", chat="scenery")), INSIDE, park, marks))
        self.assertTrue(fc.observe(decode(pick(INSIDE)), INSIDE, park, marks))
        self.assertEqual(marks, {})

    def test_history_failure_does_not_hide_location_failure(self):
        self.server.verify_area = OTHER
        with patch.object(settings, "atomic_write", side_effect=OSError("full disk")):
            with self.assertRaisesRegex(client.GameError, "Could not verify.*full disk"):
                self.run_export()

    def test_interrupt_mid_move_returns_and_verifies(self):
        self.server.fail[INSIDE] = KeyboardInterrupt()
        with self.assertRaisesRegex(client.GameError, "Scan interrupted.*Verified return"):
            self.run_export()
        self.assertEqual(self.server.calls[-2:], [START, client.USER_GET])
        self.assertFalse(self.dest.exists())

    def test_missing_manifest_and_unknown_start_stop_before_writes(self):
        original = self.server.hashes.pop("ParkQuestStepAction")
        with self.assertRaisesRegex(client.GameError, "required Park tables"):
            self.run_export()
        self.assertNotIn(client.AUTH_LOGIN, self.server.calls)
        self.server.hashes["ParkQuestStepAction"] = original
        self.server.area = "unrecognized"
        with self.assertRaisesRegex(client.GameError, "Unknown starting area"):
            self.run_export()
        self.assertNotIn(fc.HOME, self.server.calls)

    def test_changed_quest_data_must_refresh_before_login(self):
        self.server.hashes["ParkQuestStepAction"] = "new"
        with self.assertRaisesRegex(client.GameError, "data not current"):
            self.run_export()
        self.assertNotIn(client.AUTH_LOGIN, self.server.calls)
        self.download.side_effect = None
        self.download.return_value = park_data.load("base", "eng", park_snapshot.HASHES)
        self.run_export()
        self.server.version = "another-unrelated-change"
        self.run_export()
        self.assertEqual(self.download.call_count, 2)
        self.assertEqual(self.logs.count("Updating the Free Chat map and quest rules…"), 2)

    def test_existing_profile_and_history_scope(self):
        profile.write(profile.build(decode(s(fc.USER,s(2,"player"))), chats=[
            {"parkTalkFreeId":"historic","alreadyReadCharacterIds":["old"]}]), self.root, full_scan=True)
        self.assertIn("historic", str(self.run_export()[0]))
        self.dest.unlink()
        self.assertIn("historic", str(self.run_export()[0]))
        self.server.uid = "different"
        self.assertNotIn("historic", str(self.run_export()[0]))
        self.assertFalse(fc._history("jp", "player")[1])

    def test_bad_history_stops_before_moving(self):
        path, _ = fc._history("us","player")
        path.parent.mkdir(parents=True)
        path.write_text("{")
        with self.assertRaisesRegex(client.GameError, "Cannot read saved"):
            self.run_export()
        self.assertNotIn(fc.HOME, self.server.calls)
        self.assertEqual(path.read_text(), "{")


if __name__ == "__main__":
    unittest.main()
