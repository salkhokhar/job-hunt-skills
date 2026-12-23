#!/usr/bin/env python3
"""Sweep public Greenhouse, Ashby, and Lever job boards defined in a JSON file.

Usage:
  python scripts/board_sweep.py --boards boards.json --out _runs/raw/sweep-today --keywords "ai,agent,llm,ml,backend,data"

Example boards.json:
  {"greenhouse": ["anthropic", "cohere"], "ashby": ["openai", "linear"], "lever": ["spotify"]}
"""
import argparse
import concurrent.futures
import json
import os
import re
import time
import urllib.parse
import urllib.request


def fetch_json(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (JobBoardSweep/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def sweep_board(platform, slug):
    try:
        if platform == "greenhouse":
            url = f"https://boards-api.greenhouse.io/v1/boards/{urllib.parse.quote(slug)}/jobs"
            data = fetch_json(url)
            jobs = [
                {
                    "platform": "greenhouse",
                    "board": slug,
                    "id": str(j.get("id", "")),
                    "title": j.get("title", ""),
                    "location": (j.get("location") or {}).get("name", ""),
                    "updated_at": j.get("updated_at", ""),
                    "url": j.get("absolute_url", ""),
                    "comp": "",
                }
                for j in data.get("jobs", [])
            ]
        elif platform == "ashby":
            url = f"https://api.ashbyhq.com/posting-api/job-board/{urllib.parse.quote(slug)}?includeCompensation=true"
            data = fetch_json(url)
            jobs = [
                {
                    "platform": "ashby",
                    "board": slug,
                    "id": str(j.get("id", "")),
                    "title": j.get("title", ""),
                    "location": j.get("location", ""),
                    "updated_at": j.get("publishedAt", ""),
                    "url": j.get("jobUrl", ""),
                    "comp": (j.get("compensation") or {}).get("compensationTierSummary", ""),
                }
                for j in data.get("jobs", [])
            ]
        elif platform == "lever":
            url = f"https://api.lever.co/v0/postings/{urllib.parse.quote(slug)}?mode=json"
            data = fetch_json(url)
            jobs = [
                {
                    "platform": "lever",
                    "board": slug,
                    "id": str(j.get("id", "")),
                    "title": j.get("text", ""),
                    "location": (j.get("categories") or {}).get("location", ""),
                    "updated_at": str(j.get("createdAt", "")),
                    "url": j.get("hostedUrl", ""),
                    "comp": "",
                }
                for j in (data if isinstance(data, list) else [])
            ]
        else:
            return platform, slug, [], "unsupported platform"
        return platform, slug, jobs, "ok"
    except Exception as exc:
        return platform, slug, [], f"ERR: {exc}"


def main():
    p = argparse.ArgumentParser(description="Sweep Greenhouse, Ashby, and Lever public boards")
    p.add_argument("--boards", required=True, help="Path to boards.json")
    p.add_argument("--out", default="sweep_out", help="Output folder")
    p.add_argument("--keywords", default="", help="Comma-separated title keywords filter")
    p.add_argument("--locations", default="", help="Comma-separated location keywords filter")
    p.add_argument("--workers", type=int, default=8, help="Concurrent HTTP requests")
    args = p.parse_args()

    with open(args.boards, encoding="utf-8") as fh:
        boards = json.load(fh)

    tasks = []
    for platform in ("greenhouse", "ashby", "lever"):
        for slug in boards.get(platform, []):
            tasks.append((platform, slug))

    os.makedirs(args.out, exist_ok=True)
    all_jobs, logs = [], []

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = [pool.submit(sweep_board, pf, sl) for pf, sl in tasks]
        for fut in concurrent.futures.as_completed(futs):
            pf, sl, jobs, status = fut.result()
            logs.append(f"{pf}:{sl} -> {status} ({len(jobs)} jobs)")
            all_jobs.extend(jobs)

    kw_re = re.compile("|".join(re.escape(k.strip()) for k in args.keywords.split(",") if k.strip()), re.I) if args.keywords else None
    loc_re = re.compile("|".join(re.escape(k.strip()) for k in args.locations.split(",") if k.strip()), re.I) if args.locations else None

    filtered = []
    for j in all_jobs:
        if kw_re and not kw_re.search(j["title"]):
            continue
        if loc_re and not loc_re.search(j["location"]):
            continue
        filtered.append(j)

    with open(os.path.join(args.out, "all_jobs.json"), "w", encoding="utf-8") as fh:
        json.dump(all_jobs, fh, indent=2)
    with open(os.path.join(args.out, "matched_jobs.json"), "w", encoding="utf-8") as fh:
        json.dump(filtered, fh, indent=2)
    with open(os.path.join(args.out, "sweep.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(sorted(logs)) + "\n")

    print(f"Swept {len(tasks)} boards -> {len(all_jobs)} total jobs, {len(filtered)} matched filters -> {args.out}")


if __name__ == "__main__":
    main()
