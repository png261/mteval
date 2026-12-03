"""Zalo bot that answers questions about a mutant kill run on the build server.

Talks to the Zalo Bot Platform (https://bot.zapps.me/docs/) by long polling (getUpdates) and answers with sendMessage.
It only reads: `docker inspect` / `docker logs` of the run container and the kit directory in the mc-validity layout
(pairs.json, clean.json, sample.json, reach.json, mutants/<k>.json, tmp/k<k>/status.tsv, RUN_DONE_*). It never starts,
stops or changes anything.

Messages (the leading "/" is optional; anything not listed counts as "status", so "sao rồi" works):
  status   container state, progress, mutants still running (pairs run, timed-out pairs vs MAX_TO), server load/disk
  log [n]  last n container log lines (default 10, max 40)
  kills    kill counts over the records written so far (valid pairs only; strict = without crash/timeout cells)
  server   load, RAM, disk
  help     this list
The bot also messages every allowed chat when the container stops, a RUN_DONE_* file appears or disk use crosses
--disk-alert. Each sendMessage counts against the bot's monthly message quota.

Only chats in the allow list get answers (--allow, plus --allow-file, re-read on every message). Any other chat is told
its chat_id once and nothing else. The token is read from $ZALO_BOT_TOKEN or --token-file, never from argv.

Setup: in the Zalo app open the OA "Zalo Bot Manager", choose "Tạo bot" (name must start with "Bot"); the token arrives
as a Zalo message. Then, on the server:
    umask 077; mkdir -p ~/.config/zalo_bot; read -rs T; printf '%s\\n' "$T" > ~/.config/zalo_bot/token; unset T
    python3 zalo_status_bot.py ask "status" --container chi-codd-run3 --kit ~/chi/coddtest/kit     # no Zalo needed
    tmux new -d -s zalobot 'python3 -u zalo_status_bot.py run --container chi-codd-run3 --kit ~/chi/coddtest/kit 2>&1 | tee -a bot.log'
Message the bot, read the chat_id it replies with, then: echo <chat_id> >> ~/.config/zalo_bot/allowed
Standard library only, so it runs with the server's system python3.
"""

import argparse
import collections
import json
import os
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

API_URL = "https://bot-api.zaloplatforms.com/bot{token}/{method}"
CONF = Path.home() / ".config" / "zalo_bot"
MAX_TEXT = 2000  # sendMessage accepts 1..2000 characters
LOG_DEFAULT, LOG_MAX = 10, 40
PROGRESS = re.compile(r"^(?P<i>\d+)/(?P<n>\d+) k(?P<k>\d+) (?P<status>\S+)(?: killed=(?P<killed>\d+)/(?P<reached>\d+))?")
CLOCK = re.compile(r"^\[\d\d:\d\d:\d\d\] ")
HELP = ("Lệnh (có hoặc không có dấu /):\n"
        "status - tình hình run: container, tiến độ, mutant đang chạy, máy\n"
        "log [n] - n dòng log cuối của container (mặc định 10, tối đa 40)\n"
        "kills - số mutant bị kill trên các record đã có\n"
        "server - load, RAM, ổ đĩa\n"
        "Tin nhắn khác được hiểu là status.")


def log(msg: str) -> None:
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {msg}", flush=True)


def parse_ts(ts: str) -> datetime:
    """Docker RFC 3339 timestamp (nanoseconds, trailing Z) -> aware UTC datetime."""
    return datetime.strptime(ts[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def fmt_time(dt: datetime) -> str:
    return dt.astimezone().strftime("%H:%M %d/%m")


def fmt_dur(seconds: float) -> str:
    m = max(0, int(seconds // 60))
    if m == 0:
        return "<1 phút"
    return f"{m // 60}h{m % 60:02d}" if m >= 60 else f"{m} phút"


def clip(text: str) -> str:
    text = text or "(trống)"
    return text if len(text) <= MAX_TEXT else text[:MAX_TEXT - 1] + "…"


def clip_tail(text: str) -> str:
    """Keep the end of a long log: the newest lines matter."""
    return text if len(text) <= MAX_TEXT else "…" + text[-(MAX_TEXT - 1):]


# ---------------------------------------------------------------- docker


def docker(*args: str, merge: bool = False) -> tuple[int, str]:
    r = subprocess.run(["docker", *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT if merge else subprocess.DEVNULL,
                       text=True, encoding="utf-8", errors="replace", timeout=60)
    return r.returncode, r.stdout


def container_state(name: str) -> dict | None:
    rc, out = docker("inspect", name)
    if rc != 0:
        return None
    info = json.loads(out)[0]
    st = info["State"]
    env = dict(e.split("=", 1) for e in info["Config"].get("Env") or [] if "=" in e)
    finished = None if st["FinishedAt"].startswith("0001") else parse_ts(st["FinishedAt"])
    return {"status": st["Status"], "started": parse_ts(st["StartedAt"]), "finished": finished,
            "exit_code": st.get("ExitCode"), "oom": bool(st.get("OOMKilled")), "env": env}


def log_lines(name: str, tail: int) -> list[str]:
    rc, out = docker("logs", "-t", "--tail", str(tail), name, merge=True)
    return out.splitlines() if rc == 0 else []


def split_line(line: str) -> tuple[datetime | None, str]:
    """'<docker ts> [hh:mm:ss] text' -> (UTC time, text). The bracketed clock is in the container's TZ and is dropped."""
    ts, _, rest = line.partition(" ")
    try:
        at = parse_ts(ts)
    except ValueError:
        return None, line
    return at, CLOCK.sub("", rest)


def last_progress(lines: list[str]) -> dict | None:
    """Last 'i/n k<k> <status> [killed=a/b]' line of a mull_km.py / codd_run.py log."""
    for line in reversed(lines):
        at, text = split_line(line)
        m = PROGRESS.match(text)
        if m:
            d: dict = {k: (v if k == "status" or v is None else int(v)) for k, v in m.groupdict().items()}
            d["at"] = at
            return d
    return None


def run_settings(lines: list[str]) -> dict:
    """'todo 303 MAX_TO 50 T_SIDE 600' -> {'todo': 303, 'MAX_TO': 50, 'T_SIDE': 600}, if that line is in the tail."""
    for line in lines:
        words = split_line(line)[1].split()
        if words[:1] == ["todo"]:
            return {words[i]: int(words[i + 1]) for i in range(0, len(words) - 1, 2) if words[i + 1].isdigit()}
    return {}


# ---------------------------------------------------------------- kit directory


def load_json(path: Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


_reach_cache: dict = {}


def reach_sizes(kit: Path) -> dict[int, int]:
    """Mutant k -> number of pairs reaching its line (sample.json + reach.json keyed 'file:line'). Cached by mtime."""
    rp, sp = kit / "reach.json", kit / "sample.json"
    if not rp.exists() or not sp.exists():
        return {}
    key = (str(kit), rp.stat().st_mtime, sp.stat().st_mtime)
    if _reach_cache.get("key") != key:
        reach = load_json(rp)
        _reach_cache.update(key=key, sizes={int(m["k"]): len(reach.get(f"{m['file']}:{m['line']}", []))
                                             for m in load_json(sp)["sample"]})
    return _reach_cache["sizes"]


def record_ids(kit: Path) -> set[str]:
    d = kit / "mutants"
    return {p.stem for p in d.glob("*.json")} if d.is_dir() else set()


def unfinished(kit: Path) -> list[dict]:
    """Mutants with a tmp/k<k>/ work dir but no mutants/<k>.json record: the ones running now (or left by a stopped run).
    status.tsv rows are '<pair><side a|b>\\t<exit|sig|timeout>\\t<code>\\t<seconds>'."""
    tmp = kit / "tmp"
    if not tmp.is_dir():
        return []
    done, sizes, out = record_ids(kit), reach_sizes(kit), []
    for d in sorted(tmp.glob("k*"), key=lambda p: p.name):
        k = d.name[1:]
        if not k.isdigit() or k in done:
            continue
        st = d / "status.tsv"
        sides: dict = collections.defaultdict(set)
        if st.exists():
            for row in st.read_text(encoding="utf-8", errors="replace").splitlines():
                f = row.split("\t")
                if len(f) >= 2 and len(f[0]) > 1:
                    sides[f[0][:-1]].add(f[1])
        out.append({"k": int(k), "pairs": len(sides), "timed_out": sum("timeout" in s for s in sides.values()),
                    "reached": sizes.get(int(k)), "updated": datetime.fromtimestamp((st if st.exists() else d).stat().st_mtime)})
    return out


def kill_counts(kit: Path) -> dict:
    """Same counting as experiments/run_sqlite_codd_kills.py killed_by(): valid pairs only (clean.json status 'pass');
    strict drops crash and timeout cells."""
    pairs, clean = load_json(kit / "pairs.json"), load_json(kit / "clean.json")
    valid = {int(p["id"]) for p in pairs if clean.get(str(p["id"]), {}).get("status") == "pass"}
    c = collections.Counter(pairs=len(pairs), valid=len(valid))
    for f in (kit / "mutants").glob("*.json"):
        try:
            r = load_json(f)
        except ValueError:  # a record being written right now
            c["unreadable"] += 1
            continue
        c["records"] += 1
        killed = {int(p) for p in r.get("killed", []) if int(p) in valid}
        bad = {int(p) for p in r.get("crashed", [])} | {int(p) for p in r.get("timedout", [])}
        c["killed"] += bool(killed)
        c["killed_strict"] += bool(killed - bad)
        c["aborted"] += bool(r.get("aborted_after_timeouts"))
        c["prefix_timeout"] += bool(r.get("prefix_timeout"))
    return dict(c)


def covered_count(kit: Path) -> int | None:
    sp = kit / "sample.json"
    return sum(bool(m.get("covered")) for m in load_json(sp)["sample"]) if sp.exists() else None


def done_markers(kit: Path) -> list[Path]:
    return sorted(kit.glob("RUN_DONE*"))


# ---------------------------------------------------------------- server


def server_lines(path: Path) -> list[str]:
    out = []
    if hasattr(os, "getloadavg"):
        l1, l5, l15 = os.getloadavg()
        out.append(f"Load {l1:.1f} / {l5:.1f} / {l15:.1f} trên {os.cpu_count()} core")
    try:
        mem = {k: int(v.split()[0]) for k, v in (ln.split(":", 1) for ln in Path("/proc/meminfo").read_text().splitlines())}
        out.append(f"RAM trống {mem['MemAvailable'] / 2**20:.0f}/{mem['MemTotal'] / 2**20:.0f} GB")
    except (OSError, KeyError, ValueError):
        pass
    out.append(f"Ổ đĩa {disk_fraction(path):.0%} (còn {shutil.disk_usage(path).free / 2**30:.0f} GB)")
    return out


def disk_fraction(path: Path) -> float:
    """Use% as df prints it: used / (used + available to non-root). used / total never reaches 100% for a normal user
    because of the blocks reserved for root."""
    du = shutil.disk_usage(path)
    return du.used / (du.used + du.free)


# ---------------------------------------------------------------- replies


def status_text(container: str, kit: Path) -> str:
    now = datetime.now(timezone.utc)
    st = container_state(container)
    lines = log_lines(container, 400) if st else []
    out = []
    if st is None:
        out.append(f"Không thấy container {container}.")
    elif st["status"] == "running":
        out.append(f"{container}: đang chạy {fmt_dur((now - st['started']).total_seconds())} (từ {fmt_time(st['started'])})")
    else:
        end = f" lúc {fmt_time(st['finished'])}" if st["finished"] else ""
        oom = ", bị OOM kill" if st["oom"] else ""
        out.append(f"{container}: {st['status']}{end}, exit code {st['exit_code']}{oom}")
    for m in done_markers(kit):
        out.append(f"XONG: có {m.name} ({datetime.fromtimestamp(m.stat().st_mtime):%H:%M %d/%m})")
    p = last_progress(lines)
    if p:
        killed = f" killed={p['killed']}/{p['reached']}" if p["killed"] is not None else ""
        ago = f" ({fmt_dur((now - p['at']).total_seconds())} trước)" if p["at"] else ""
        when = fmt_time(p["at"]) if p["at"] else "?"
        out.append(f"Tiến độ {p['i']}/{p['n']}, dòng cuối {when}{ago}: k{p['k']} {p['status']}{killed}")
    cov = covered_count(kit)
    out.append(f"Record {len(record_ids(kit))}" + (f"/{cov} mutant được phủ" if cov else " mutant"))
    running = unfinished(kit)
    if running:
        max_to = run_settings(lines).get("MAX_TO") or (st or {}).get("env", {}).get("MAX_TO") or "?"
        label = "Đang chạy" if st and st["status"] == "running" else "Dở dang (container không chạy)"
        out.append(f"{label} (dừng mutant khi đủ {max_to} pair timeout):")
        for u in running:
            reached = f"/{u['reached']}" if u["reached"] is not None else ""
            out.append(f"- k{u['k']}: {u['pairs']}{reached} pair, {u['timed_out']} timeout, cập nhật {u['updated']:%H:%M}")
    out += server_lines(kit)
    return "\n".join(out)


def kills_text(kit: Path) -> str:
    c = kill_counts(kit)
    text = (f"{c.get('records', 0)} record, {c['valid']}/{c['pairs']} pair hợp lệ\n"
            f"Bị kill: {c.get('killed', 0)} (strict, bỏ ô crash/timeout: {c.get('killed_strict', 0)})\n"
            f"Dừng vì timeout: {c.get('aborted', 0)} (prefix_timeout {c.get('prefix_timeout', 0)})")
    if c.get("unreadable"):
        text += f"\nĐang ghi dở: {c['unreadable']} file"
    return text + "\nChưa phải kết quả cuối khi run còn chạy."


def log_text(container: str, arg: str) -> str:
    n = min(int(arg), LOG_MAX) if arg.isdigit() and int(arg) > 0 else LOG_DEFAULT
    lines = log_lines(container, n)
    if not lines:
        return f"Không đọc được log của {container}."
    return clip_tail("\n".join(split_line(ln)[1] for ln in lines))


def reply_for(text: str, container: str, kit: Path) -> str:
    words = text.strip().lower().lstrip("/").split()
    cmd, arg = (words[0] if words else ""), (words[1] if len(words) > 1 else "")
    if cmd in ("help", "start", "?", "lệnh"):
        return HELP
    if cmd in ("log", "logs"):
        return log_text(container, arg)
    if cmd in ("kill", "kills"):
        return clip(kills_text(kit))
    if cmd in ("server", "máy"):
        return clip("\n".join(server_lines(kit)))
    return clip(status_text(container, kit))


# ---------------------------------------------------------------- Zalo Bot API


class ZaloBot:
    def __init__(self, token: str, poll_timeout: int = 30):
        self.token, self.poll_timeout = token, poll_timeout

    def scrub(self, text: str) -> str:
        return text.replace(self.token, "***")

    def call(self, method: str, payload: dict | None = None, timeout: float = 30) -> dict:
        req = urllib.request.Request(API_URL.format(token=self.token, method=method), data=json.dumps(payload or {}).encode(),
                                     headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                body = r.read()
        except urllib.error.HTTPError as e:  # the API also reports errors in a JSON body
            body = e.read()
        try:
            return json.loads(body)
        except ValueError:
            return {"ok": False, "error_code": None, "description": self.scrub(body[:200].decode("utf-8", "replace"))}

    def get_updates(self) -> list[dict]:
        r = self.call("getUpdates", {"timeout": str(self.poll_timeout)}, timeout=self.poll_timeout + 15)
        if not r.get("ok"):
            if r.get("error_code") == 408:  # no new event within the timeout
                return []
            raise RuntimeError(f"getUpdates: {r.get('error_code')} {r.get('description')}")
        res = r.get("result")
        return res if isinstance(res, list) else [res] if res else []  # documented as one event object

    def send(self, chat_id: str, text: str) -> None:
        r = self.call("sendMessage", {"chat_id": chat_id, "text": clip(text)})
        if not r.get("ok"):
            log(f"sendMessage to {chat_id} failed: {r.get('error_code')} {r.get('description')}")


def read_token(token_file: Path) -> str:
    token = os.environ.get("ZALO_BOT_TOKEN", "").strip()
    if not token and token_file.exists():
        if os.name == "posix" and token_file.stat().st_mode & 0o077:
            log(f"warning: {token_file} is readable by other users; run chmod 600 {token_file}")
        token = token_file.read_text(encoding="utf-8").strip()
    if not token:
        sys.exit(f"no bot token: set ZALO_BOT_TOKEN or write it to {token_file}")
    return token


def allowed_chats(allow: list[str], allow_file: Path) -> set[str]:
    ids = {a.strip() for a in allow if a.strip()}
    if allow_file.exists():
        ids |= {ln.split("#")[0].strip() for ln in allow_file.read_text(encoding="utf-8").splitlines()} - {""}
    return ids


# ---------------------------------------------------------------- alerts


def watch_state(container: str, kit: Path, disk_alert: float) -> dict:
    st = container_state(container)
    return {"running": bool(st and st["status"] == "running"), "done": [m.name for m in done_markers(kit)],
            "disk_high": disk_fraction(kit) >= disk_alert}


def alert_text(old: dict, new: dict, container: str, kit: Path) -> str | None:
    """A message when something worth a push happened between two watch states, else None."""
    events = []
    if old["running"] and not new["running"]:
        events.append(f"{container} đã dừng.")
    if set(new["done"]) - set(old["done"]):
        events.append("Run đã xong: " + ", ".join(sorted(set(new["done"]) - set(old["done"]))))
    if new["disk_high"] and not old["disk_high"]:
        events.append("Ổ đĩa server sắp đầy.")
    if not events:
        return None
    return clip("⚠ " + " ".join(events) + "\n\n" + status_text(container, kit))


# ---------------------------------------------------------------- main loop


def handle(bot: ZaloBot, update: dict, args, told: set[str]) -> None:
    msg = update.get("message") or {}
    chat_id = str((msg.get("chat") or {}).get("id") or "")
    if not chat_id:
        return
    who = (msg.get("from") or {}).get("display_name", "?")
    text = msg.get("text")
    log(f"{update.get('event_name')} from {who} chat {chat_id}: {text!r}")
    if chat_id not in allowed_chats(args.allow, args.allow_file):
        if chat_id not in told:
            told.add(chat_id)
            bot.send(chat_id, f"Chat này chưa được phép. chat_id: {chat_id}\nTrên server: echo {chat_id} >> {args.allow_file}")
        return
    if not isinstance(text, str):
        bot.send(chat_id, HELP)
        return
    try:
        reply = reply_for(text, args.container, args.kit)
    except Exception as e:  # keep serving; tell the asker what broke
        log(f"error answering {text!r}: {e!r}")
        reply = f"Lỗi khi đọc trạng thái: {bot.scrub(repr(e))[:300]}"
    bot.send(chat_id, reply)


def run(args) -> None:
    bot = ZaloBot(read_token(args.token_file), args.poll_timeout)
    me = bot.call("getMe")
    if not me.get("ok"):
        sys.exit(f"getMe failed: {me.get('error_code')} {me.get('description')}")
    log(f"bot {me['result'].get('account_name')} ready; container {args.container}, kit {args.kit}; "
        f"allowed chats: {sorted(allowed_chats(args.allow, args.allow_file)) or 'none yet'}")
    told: set[str] = set()
    state, last_watch, backoff = watch_state(args.container, args.kit, args.disk_alert), time.monotonic(), 5
    while True:
        try:
            for update in bot.get_updates():
                handle(bot, update, args, told)
            backoff = 5
        except Exception as e:  # network trouble or API errors: wait and poll again
            log(f"poll error: {bot.scrub(repr(e))}; retry in {backoff}s")
            time.sleep(backoff)
            backoff = min(backoff * 2, 300)
        if args.watch_interval > 0 and time.monotonic() - last_watch >= args.watch_interval:
            last_watch = time.monotonic()
            try:
                new = watch_state(args.container, args.kit, args.disk_alert)
                text = alert_text(state, new, args.container, args.kit)
                state = new
                if text:
                    chats = allowed_chats(args.allow, args.allow_file)
                    log(f"alert to {len(chats)} chat(s): {text.splitlines()[0]}")
                    for chat_id in chats:
                        bot.send(chat_id, text)
            except Exception as e:
                log(f"watch error: {e!r}")


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("mode", choices=["run", "ask"], help="run: serve the Zalo bot; ask: print the reply to TEXT, no Zalo")
    ap.add_argument("text", nargs="?", default="status", help="ask mode: the message to answer")
    ap.add_argument("--container", required=True, help="docker container of the kill run, e.g. chi-codd-run3")
    ap.add_argument("--kit", type=Path, required=True, help="kit directory mounted in the container (mutants/, tmp/, ...)")
    ap.add_argument("--allow", action="append", default=[], help="chat_id allowed to ask (repeatable)")
    ap.add_argument("--allow-file", type=Path, default=CONF / "allowed", help="one chat_id per line, re-read per message")
    ap.add_argument("--token-file", type=Path, default=CONF / "token", help="used when $ZALO_BOT_TOKEN is not set")
    ap.add_argument("--poll-timeout", type=int, default=30, help="getUpdates long-poll timeout in seconds")
    ap.add_argument("--watch-interval", type=int, default=300, help="seconds between alert checks; 0 = no alerts")
    ap.add_argument("--disk-alert", type=float, default=0.97, help="alert once disk use reaches this fraction")
    args = ap.parse_args(argv)
    args.kit = args.kit.expanduser()
    if args.mode == "ask":
        print(reply_for(args.text, args.container, args.kit))
    else:
        run(args)


if __name__ == "__main__":
    main()
