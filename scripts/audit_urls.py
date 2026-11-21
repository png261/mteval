import re
import glob
import json
import urllib.request
import urllib.error
import time
import os
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_DIR = Path(__file__).resolve().parent.parent

PATTERNS = [
    "mteval/**/*.json",
    "docs/*.md",
    "README.md",
    "factory/*.py",
    "mteval_dataset/**/realbugs.json",
    "mteval_dataset/**/real_defects.json"
]

def find_urls():
    files = []
    for p in PATTERNS:
        files.extend(glob.glob(str(BASE_DIR / p), recursive=True))

    url_to_files = defaultdict(set)
    for f in set(files):
        try:
            with open(f, "r", encoding="utf-8", errors="ignore") as fp:
                content = fp.read()
                # Find markdown links, json links, raw urls
                raw_urls = re.findall(r'https?://[^\s\"\'<>`]+', content)
                for u in raw_urls:
                    u = u.rstrip(".,;)\"\'`}]")
                    if "github.com" in u or "gitlab" in u or "sqlite.org" in u or "doi.org" in u or "zenodo.org" in u:
                        url_to_files[u].add(f.replace(str(BASE_DIR) + "/", ""))
        except Exception as e:
            pass
    return url_to_files

def check_single_url(url):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            return url, resp.status, str(resp.geturl())
    except urllib.error.HTTPError as e:
        return url, e.code, str(e)
    except Exception as e:
        return url, -1, str(e)

def main():
    url_to_files = find_urls()
    print(f"Found {len(url_to_files)} unique URLs across codebase.")

    results = {}
    with ThreadPoolExecutor(max_workers=8) as executor:
        future_to_url = {executor.submit(check_single_url, u): u for u in url_to_files}
        count = 0
        for future in as_completed(future_to_url):
            url, status, details = future.result()
            results[url] = {
                "status": status,
                "details": details,
                "files": list(url_to_files[url])
            }
            count += 1
            if count % 20 == 0 or count == len(url_to_files):
                print(f"Checked {count}/{len(url_to_files)} URLs...")

    # Group results
    status_groups = defaultdict(list)
    for u, data in results.items():
        status_groups[data["status"]].append((u, data))

    print("\n" + "="*50)
    print("AUDIT SUMMARY BY HTTP STATUS:")
    for status, items in sorted(status_groups.items(), key=lambda x: str(x[0])):
        print(f"Status {status}: {len(items)} URLs")
    print("="*50)

    # Save detailed report
    report_path = BASE_DIR / "experiments" / "outputs" / "url_audit_report.json"
    os.makedirs(os.path.dirname(report_path), exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as fp:
        json.dump(results, fp, indent=2)
    print(f"Detailed JSON saved to {report_path}")

    # Print 404s and failures
    bad_statuses = [s for s in status_groups if s not in (200, 301, 302, 308)]
    print("\nBROKEN / NON-200 URLs:")
    for s in bad_statuses:
        print(f"\n--- Status {s} ({len(status_groups[s])} URLs) ---")
        for u, d in status_groups[s]:
            print(f"URL: {u}")
            print(f"Files: {', '.join(d['files'])}")
            print(f"Details: {d['details']}")

if __name__ == "__main__":
    main()
