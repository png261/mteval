import importlib.util
import json
from pathlib import Path
from types import SimpleNamespace

SPEC = importlib.util.spec_from_file_location("zbot", Path(__file__).resolve().parents[1] / "tools" / "monitor" / "zalo_status_bot.py")
zbot = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(zbot)

# Lines as `docker logs -t` prints them for codd_run.py (container clock in brackets, UTC timestamp first).
LOG = [
    "2026-12-02T04:52:02.758792067Z [06:52:02] todo 303 MAX_TO 50 T_SIDE 600",
    "2026-12-02T04:52:02.774450108Z [06:52:02] 1/303 k182 reused previous run: timedout=50 killed=3 elapsed=0s",
    "2026-12-02T05:27:30.543481972Z [07:27:30] 299/303 k1985 prefix_timeout killed=0/1000 timedout=50 660.7s elapsed=2128s",
    "2026-12-02T06:16:23.519235924Z [08:16:23] 301/303 k1982 ok killed=2/17 timedout=3 3603.6s elapsed=5061s",
]


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj), encoding="utf-8")


def make_kit(root: Path) -> Path:
    """3 pairs (pair 2 not valid), 3 sampled mutants: k0 killed on a clean cell, k1 killed only on a crash cell, k2 running."""
    write(root / "pairs.json", [{"id": 0, "mr": "A"}, {"id": 1, "mr": "A"}, {"id": 2, "mr": "B"}])
    write(root / "clean.json", {"0": {"status": "pass"}, "1": {"status": "pass"}, "2": {"status": "fail"}})
    write(root / "sample.json", {"sample": [{"k": k, "file": "s.c", "line": 10 + k, "covered": True} for k in range(3)]})
    write(root / "reach.json", {"s.c:10": [0, 1], "s.c:11": [0, 1, 2], "s.c:12": [0, 1, 2]})
    write(root / "mutants" / "0.json", {"k": 0, "killed": [0, 2], "crashed": [], "timedout": []})
    write(root / "mutants" / "1.json", {"k": 1, "killed": [1, 2], "crashed": [1], "timedout": [0],
                                        "aborted_after_timeouts": True, "prefix_timeout": True})
    (root / "tmp" / "k1").mkdir(parents=True)  # finished: has a record, not reported as running
    (root / "tmp" / "k2").mkdir(parents=True)
    (root / "tmp" / "k2" / "status.tsv").write_text(
        "p0a\texit\t1\t0.001\np0b\ttimeout\t0\t600.000\np1a\texit\t1\t0.001\np1b\tsig\t11\t0.002\np2a\ttimeout\t0\t600.000\n",
        encoding="utf-8")
    return root


def test_log_parsing():
    at, text = zbot.split_line(LOG[3])
    assert at.isoformat() == "2026-12-02T06:16:23+00:00"
    assert text.startswith("301/303 k1982 ok")
    p = zbot.last_progress(LOG)
    assert (p["i"], p["n"], p["k"], p["status"], p["killed"], p["reached"]) == (301, 303, 1982, "ok", 2, 17)
    reused = zbot.last_progress(LOG[:2])
    assert (reused["k"], reused["status"], reused["killed"]) == (182, "reused", None)
    assert zbot.run_settings(LOG) == {"todo": 303, "MAX_TO": 50, "T_SIDE": 600}
    assert zbot.last_progress(["garbage", ""]) is None


def test_kit_readers(tmp_path):
    kit = make_kit(tmp_path)
    running = zbot.unfinished(kit)
    assert [(u["k"], u["pairs"], u["timed_out"], u["reached"]) for u in running] == [(2, 3, 2, 3)]
    c = zbot.kill_counts(kit)
    assert (c["pairs"], c["valid"], c["records"]) == (3, 2, 2)
    assert (c["killed"], c["killed_strict"], c["aborted"], c["prefix_timeout"]) == (2, 1, 1, 1)
    assert zbot.covered_count(kit) == 3
    assert zbot.done_markers(kit) == []
    (kit / "RUN_DONE_maxto50").write_text("done\n")
    assert [m.name for m in zbot.done_markers(kit)] == ["RUN_DONE_maxto50"]


def test_replies(tmp_path, monkeypatch):
    kit = make_kit(tmp_path)
    state = {"status": "running", "started": zbot.parse_ts("2026-12-02T04:52:02.5Z"), "finished": None,
             "exit_code": 0, "oom": False, "env": {"MAX_TO": "50"}}
    monkeypatch.setattr(zbot, "container_state", lambda name: state)
    monkeypatch.setattr(zbot, "log_lines", lambda name, tail: LOG[-tail:])
    status = zbot.reply_for("sao rồi", "run3", kit)
    assert "run3: đang chạy" in status and "Tiến độ 301/303" in status
    assert "Record 2/3" in status and "- k2: 3/3 pair, 2 timeout" in status and "dừng mutant khi đủ 50" in status
    assert zbot.reply_for("/help", "run3", kit) == zbot.HELP
    assert zbot.reply_for("log 2", "run3", kit).splitlines() == [zbot.split_line(ln)[1] for ln in LOG[-2:]]
    assert "Bị kill: 2 (strict, bỏ ô crash/timeout: 1)" in zbot.reply_for("Kills", "run3", kit)
    assert "Ổ đĩa" in zbot.reply_for("server", "run3", kit)
    assert len(zbot.clip("x" * 5000)) == zbot.MAX_TEXT
    assert zbot.clip_tail("ab" * 3000).endswith("ab")


def test_disk_fraction_matches_df(monkeypatch):
    # df Use% = used / (used + available): 1700 / 1802 = 94%; used / total would say 89% (reserved blocks)
    usage = SimpleNamespace(total=1900, used=1700, free=102)
    monkeypatch.setattr(zbot.shutil, "disk_usage", lambda path: usage)
    assert round(zbot.disk_fraction(Path(".")), 3) == round(1700 / 1802, 3)
    assert "Ổ đĩa 94% (còn 0 GB)" in zbot.server_lines(Path("."))


def test_alerts(tmp_path, monkeypatch):
    kit = make_kit(tmp_path)
    monkeypatch.setattr(zbot, "status_text", lambda container, kit: "STATUS")
    base = {"running": True, "done": [], "disk_high": False}
    assert zbot.alert_text(base, dict(base), "run3", kit) is None
    stopped = zbot.alert_text(base, dict(base, running=False, done=["RUN_DONE_maxto50"]), "run3", kit)
    assert "run3 đã dừng." in stopped and "RUN_DONE_maxto50" in stopped and stopped.endswith("STATUS")
    assert "Ổ đĩa" in zbot.alert_text(base, dict(base, disk_high=True), "run3", kit)
    assert zbot.alert_text(dict(base, disk_high=True), dict(base, disk_high=True), "run3", kit) is None


def test_get_updates_shapes(monkeypatch):
    bot = zbot.ZaloBot("TOKEN123")
    event = {"event_name": "message.text.received", "message": {"chat": {"id": "c1"}, "text": "hi"}}
    for answer, expected in (({"ok": False, "error_code": 408}, []), ({"ok": True, "result": event}, [event]),
                             ({"ok": True, "result": [event, event]}, [event, event]), ({"ok": True, "result": None}, [])):
        monkeypatch.setattr(bot, "call", lambda method, payload=None, timeout=30, a=answer: a)
        assert bot.get_updates() == expected
    monkeypatch.setattr(bot, "call", lambda method, payload=None, timeout=30: {"ok": False, "error_code": 401, "description": "bad"})
    try:
        bot.get_updates()
    except RuntimeError as e:
        assert "401" in str(e)
    else:
        raise AssertionError("expected RuntimeError")
    assert bot.scrub("url /botTOKEN123/getMe") == "url /bot***/getMe"


def test_handle_allow_list(tmp_path, monkeypatch):
    sent = []
    bot = SimpleNamespace(send=lambda chat_id, text: sent.append((chat_id, text)), scrub=lambda t: t)
    allow_file = tmp_path / "allowed"
    args = SimpleNamespace(allow=[], allow_file=allow_file, container="run3", kit=tmp_path)
    monkeypatch.setattr(zbot, "reply_for", lambda text, container, kit: f"reply:{text}")
    told: set = set()
    upd = {"event_name": "message.text.received", "message": {"from": {"display_name": "Chi"}, "chat": {"id": "c9"}, "text": "status"}}
    zbot.handle(bot, upd, args, told)
    zbot.handle(bot, upd, args, told)  # a stranger is told its chat_id once, then ignored
    assert len(sent) == 1 and sent[0][0] == "c9" and "chat_id: c9" in sent[0][1]
    allow_file.write_text("c9  # me\n", encoding="utf-8")  # re-read on every message, no restart
    zbot.handle(bot, upd, args, told)
    assert sent[-1] == ("c9", "reply:status")
    zbot.handle(bot, {"message": {"chat": {"id": "c9"}}}, args, told)  # sticker/photo: no text
    assert sent[-1] == ("c9", zbot.HELP)
