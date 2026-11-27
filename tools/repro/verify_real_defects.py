#!/usr/bin/env python3
"""Verify the Defect4MR real-defect catalog (mteval/data/REAL_DEFECTS_49_MASTER.json).

Offline checks (always run) look at internal consistency: unique ids, header counts, sources present,
pinned commits, and agreement with docs/DEFECT4MR_BENCHMARK.md. `--online` additionally resolves every
source URL upstream (GitHub via the API, GitLab via its API, anything else over HTTP) and requires that
each referenced PR is merged and each pinned 40-character SHA exists.

This proves the *reported defect and fix exist*. It does not prove the metamorphic relation fails on the
buggy arm and passes on the fixed arm; that needs a two-arm execution and is not checked here.

    python tools/repro/verify_real_defects.py             # offline
    python tools/repro/verify_real_defects.py --online    # also hit GitHub/GitLab
    python tools/repro/verify_real_defects.py --online --strict --json report.json

Exit status 1 when there is any error (or any warning with --strict).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "mteval" / "data" / "REAL_DEFECTS_49_MASTER.json"
DOC = ROOT / "docs" / "DEFECT4MR_BENCHMARK.md"
SHA40 = re.compile(r"\b[0-9a-f]{40}\b")
STATUSES = {"verified_full", "candidate_full"}


def _token() -> str | None:
    if os.environ.get("GITHUB_TOKEN"):
        return os.environ["GITHUB_TOKEN"]
    try:
        out = subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, timeout=10)
        return out.stdout.strip() or None if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def _get(url: str, headers: dict[str, str] | None = None, timeout: int = 20) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "mteval-verify/1.0", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read(200_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, ""
    except (urllib.error.URLError, TimeoutError, OSError) as e:
        return -1, str(e)


def _json(url: str, headers: dict[str, str] | None = None) -> tuple[int, dict]:
    code, body = _get(url, headers)
    try:
        return code, json.loads(body) if body else {}
    except json.JSONDecodeError:
        return code, {}


def _first(text: str) -> str:
    return (text.splitlines() or [""])[0][:80]


def resolve(url: str, token: str | None) -> tuple[str, str]:
    """Return (verdict, detail); verdict is ok | missing | unverifiable."""
    gh = {"Authorization": f"Bearer {token}"} if token else {}
    if m := re.match(r"https://github\.com/([^/]+)/([^/]+)/(commit|pull|issues)/([0-9a-fA-F]+|\d+)", url):
        owner, repo, kind, ref = m.groups()
        api = {"commit": "commits", "pull": "pulls", "issues": "issues"}[kind]
        code, data = _json(f"https://api.github.com/repos/{owner}/{repo}/{api}/{ref}", gh)
        if code == 200:
            if kind == "pull" and not data.get("merged"):
                return "missing", f"PR not merged (state={data.get('state')})"
            return "ok", _first(data.get("title") or data.get("commit", {}).get("message", ""))
        return ("missing", f"HTTP {code}") if code in (404, 410, 422) else ("unverifiable", f"HTTP {code}")
    if m := re.match(r"https://gitlab\.com/([^/]+/[^/]+)/-/(commit|issues|work_items|merge_requests)/([0-9a-f]+|\d+)", url):
        proj, kind, ref = m.groups()
        api = {"commit": "repository/commits", "issues": "issues", "work_items": "issues", "merge_requests": "merge_requests"}[kind]
        code, data = _json(f"https://gitlab.com/api/v4/projects/{urllib.parse.quote(proj, safe='')}/{api}/{ref}")
        if code == 200:
            if kind == "merge_requests" and data.get("state") != "merged":
                return "missing", f"MR not merged (state={data.get('state')})"
            return "ok", _first(data.get("title") or data.get("message", ""))
        return ("missing", f"HTTP {code}") if code in (404, 410) else ("unverifiable", f"HTTP {code}")
    code, _ = _get(url)
    if code in (200, 301, 302):
        return "ok", f"HTTP {code}"
    return ("missing", f"HTTP {code}") if code in (404, 410) else ("unverifiable", f"HTTP {code}")


def repo_of(urls: list[str]) -> str | None:
    for u in urls:
        if m := re.match(r"https://(github\.com|gitlab\.com)/([^/]+/[^/]+?)(?:/-)?/(?:commit|pull|issues|merge_requests)", u):
            return f"{m.group(1)}:{m.group(2)}"
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--online", action="store_true", help="resolve source URLs and SHAs upstream")
    ap.add_argument("--strict", action="store_true", help="fail on warnings too")
    ap.add_argument("--json", metavar="PATH", help="write the full report as JSON")
    args = ap.parse_args()

    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    defects = cat["defects"]
    errors: list[str] = []
    warnings: list[str] = []

    ids = [d["defect_id"] for d in defects]
    errors += [f"duplicate defect_id {i}" for i, n in Counter(ids).items() if n > 1]
    status = Counter(d["status"] for d in defects)
    errors += [f"{d['defect_id']}: unknown status {d['status']!r}" for d in defects if d["status"] not in STATUSES]
    for key, got in (("total_real_defects", len(defects)), ("verified_full_count", status["verified_full"]),
                     ("candidate_full_count", status["candidate_full"])):
        if cat.get(key) != got:
            errors.append(f"header {key}={cat.get(key)} but the entries give {got}")

    for d in defects:
        did, urls, rev = d["defect_id"], d.get("source_urls") or [], d.get("revisions") or {}
        if not urls:
            errors.append(f"{did}: no source_urls")
        if not rev.get("buggy") or not rev.get("fixed"):
            errors.append(f"{did}: revisions.buggy / revisions.fixed missing")
        unpinned = [s for s in ("buggy", "fixed") if not SHA40.search(rev.get(s, ""))]
        if unpinned:
            warnings.append(f"{did} [{d['status']}]: no pinned 40-character commit SHA for the {' and '.join(unpinned)} arm")
        if len((d.get("mechanism") or "").strip(" —")) < 15:
            warnings.append(f"{did}: mechanism is empty or a placeholder")
        if d["status"] == "candidate_full" and not d.get("reproducer_files"):
            warnings.append(f"{did}: candidate has no reproducer_files")

    # agreement with the documentation
    doc = DOC.read_text(encoding="utf-8")
    pat = Counter(d["pattern"] for d in defects)
    for p, n in pat.items():
        m = re.search(r"\\text\{%s\}\}\$\*\*[^\n]*?\*\*(\d+)\*\*" % re.escape(p.removeprefix("m_")), doc)
        if not m:
            warnings.append(f"docs: no row for pattern {p}")
        elif int(m.group(1)) != n:
            errors.append(f"docs: pattern {p} documented as {m.group(1)} but the catalog has {n}")
    doc_ids = set(re.findall(r"`([A-F]-[A-Z0-9]+-\d{3})`", doc))
    errors += [f"docs list {i} but the catalog does not" for i in sorted(doc_ids - set(ids))]
    errors += [f"catalog has {i} but the docs census does not" for i in sorted(set(ids) - doc_ids)]
    repos = {repo_of(d.get("source_urls") or []) for d in defects} - {None}

    report: dict = {"n_defects": len(defects), "status": dict(status), "patterns": dict(pat),
                    "distinct_upstream_repos": len(repos), "urls": {}}

    if args.online:
        token = _token()
        if not token:
            warnings.append("no GitHub token (gh auth login / GITHUB_TOKEN): unauthenticated rate limit applies")
        urls = sorted({u for d in defects for u in d.get("source_urls") or []})
        with ThreadPoolExecutor(max_workers=8) as ex:
            verdicts = dict(zip(urls, ex.map(lambda u: resolve(u, token), urls)))
        report["urls"] = {u: {"verdict": v, "detail": t} for u, (v, t) in verdicts.items()}
        for d in defects:
            vs = [verdicts[u] for u in d.get("source_urls") or []]
            for u, (v, t) in zip(d.get("source_urls") or [], vs):
                if v == "missing":
                    fatal = d["status"] == "verified_full" and "not merged" in t
                    (errors if fatal else warnings).append(f"{d['defect_id']}: {u} -> {t}")
                elif v == "unverifiable":
                    warnings.append(f"{d['defect_id']}: could not verify {u} ({t})")
            tracker = [(u, v) for u, (v, _) in zip(d.get("source_urls") or [], vs)
                       if re.search(r"/(commit|pull|issues|merge_requests|work_items)/", u)]
            if tracker and not any(v == "ok" for _, v in tracker):
                errors.append(f"{d['defect_id']}: no issue/PR/commit source resolves upstream")
            if not tracker:
                warnings.append(f"{d['defect_id']}: no issue/PR/commit URL at all (only changelogs / releases)")
            repo = repo_of(d.get("source_urls") or [])
            for side in ("buggy", "fixed"):
                for sha in sorted(set(SHA40.findall(d["revisions"].get(side, "")))):
                    if not repo or not repo.startswith("github.com:"):
                        continue  # GitLab SHAs are covered by their commit URLs above
                    v, t = resolve(f"https://github.com/{repo.split(':', 1)[1]}/commit/{sha}", token)
                    if v == "missing":
                        errors.append(f"{d['defect_id']}: {side} SHA {sha[:10]} does not exist in {repo}")

    report.update(errors=errors, warnings=warnings)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(f"{len(defects)} defects ({status['verified_full']} verified_full, {status['candidate_full']} candidate_full), "
          f"{len(repos)} upstream repos with issue/PR/commit links")
    for w in warnings:
        print("WARN ", w)
    for e in errors:
        print("ERROR", e)
    print(f"{len(errors)} error(s), {len(warnings)} warning(s)")
    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())
