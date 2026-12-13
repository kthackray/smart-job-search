#!/usr/bin/env python3
"""job-history.csv helper — safe read/upsert for the smart-job-search history file.

Run with the interpreter in isolated mode:  python3 -I job-history.py <cmd> ...

Usage (DATA_DIR defaults to ./.smart-job-search, override with --dir):
  list    [--status S] [--fit F] [--company SUBSTR] [--last N]   print rows as TSV-ish lines
  get     <id-or-url-substring>                                   print matching rows (all fields)
  upsert  < row.json                                              insert or update ONE row from a JSON object
  stats                                                            counts by status / fit / comp_verdict

Upsert rules:
  - dedup match: existing row whose job_url contains the new row's URL id
    (ashby UUID, greenhouse gh_jid, lever UUID...), else normalized (company, title)
  - insert: fills blanks with today's date for date_added/date_updated
  - update: non-empty JSON fields overwrite; date_updated = today;
    new notes text is APPENDED as " || [YYYY-MM-DD]: <text>" (history is never lost)
Writes only via the csv module (RFC-4180) — never raw string appends.
"""
import csv
import json
import sys
from datetime import date
from pathlib import Path

COLS = ("id date_added date_updated source search_terms company title location ats job_url "
        "salary_raw salary_min salary_max salary_currency salary_period posted_date freshness "
        "last_verified fit comp_verdict status applied_date stage outcome_date feedback "
        "reapply_after folder cv_used notes").split()

TODAY = date.today().isoformat()


def data_dir():
    args = sys.argv[1:]
    if "--dir" in args:
        return Path(args[args.index("--dir") + 1]).expanduser()
    return Path.cwd() / ".smart-job-search"


def path(dd):
    return dd / "job-history.csv"


def load(dd):
    p = path(dd)
    if not p.exists():
        sys.exit(f"ERROR: {p} not found (create it with the 29-col header first)")
    with p.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def save(dd, rows):
    with path(dd).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLS, extrasaction="raise")
        w.writeheader()
        w.writerows(rows)


def norm_key(row):
    return (row.get("company", "").strip().lower(), row.get("title", "").strip().lower())


def url_id(row):
    url = row.get("job_url", "")
    for marker in ("/jobs/", "/postings/", "gh_jid=", "/u/", "/j/"):
        if marker in url:
            tail = url.split(marker, 1)[1]
            for sep in ("?", "#", "/"):
                tail = tail.split(sep, 1)[0]
            if tail:
                return tail
    return url.strip()


def find_match(rows, new):
    nid = url_id(new)
    if nid:
        for r in rows:
            if r.get("job_url") and nid in r["job_url"]:
                return r
    ck = norm_key(new)
    for r in rows:
        if norm_key(r) == ck and ck[0]:
            return r
    return None


def cmd_list(dd, args):
    rows = load(dd)
    status = args[args.index("--status") + 1] if "--status" in args else None
    fit = args[args.index("--fit") + 1] if "--fit" in args else None
    company = args[args.index("--company") + 1].lower() if "--company" in args else None
    last = int(args[args.index("--last") + 1]) if "--last" in args else None
    sel = [r for r in rows
           if (not status or r["status"] == status)
           and (not fit or r["fit"] == fit)
           and (not company or company in r["company"].lower())]
    for r in sel[-last:] if last else sel:
        print(f"{r['id']} | {r['date_added']} | {r['company']} | {r['title']} | "
              f"{r['location']} | fit={r['fit']} | {r['status']} | {r['comp_verdict']} | "
              f"{r['salary_raw']} | {r['job_url']}")


def cmd_get(dd, args):
    q = args[0].lower()
    for r in load(dd):
        blob = " ".join(r.values()).lower()
        if q in r["id"].lower() or q in r["job_url"].lower() or q in blob:
            print(json.dumps(r, ensure_ascii=False, indent=1))


def cmd_upsert(dd, args):
    new = json.loads(sys.stdin.read())
    for k in new:
        if k not in COLS:
            sys.exit(f"ERROR: unknown column '{k}' (allowed: {', '.join(COLS)})")
    rows = load(dd)
    match = find_match(rows, new)
    if match is None:
        if not new.get("id"):
            slug = "-".join((new.get("company", "job") + "-" + new.get("title", "role"))
                            .lower().split())[:60]
            new["id"] = f"{slug}-{TODAY.replace('-', '')}"
        new["date_added"] = new.get("date_added") or TODAY
        new["date_updated"] = TODAY
        rows.append(new)
        action = f"INSERT {new['id']}"
    else:
        note = new.pop("notes", "")
        for k, v in new.items():
            if v:
                match[k] = v
        if note:
            sep = " | " if not match.get("notes") else " || "
            match["notes"] = (match.get("notes", "") + sep +
                              f"[{TODAY}]: {note}").strip(" |")
        match["date_updated"] = TODAY
        action = f"UPDATE {match['id']}"
    save(dd, rows)
    print(action)


def cmd_stats(dd, args):
    rows = load(dd)
    for col in ("status", "fit", "comp_verdict"):
        counts = {}
        for r in rows:
            counts[r.get(col) or "(blank)"] = counts.get(r.get(col) or "(blank)", 0) + 1
        print(col + ": " + ", ".join(f"{k}={v}" for k, v in sorted(counts.items(),
              key=lambda kv: -kv[1])))


def main():
    args = sys.argv[1:]
    if "--dir" in args:
        i = args.index("--dir")
        del args[i:i + 2]
    if not args:
        sys.exit(__doc__)
    cmd, rest = args[0], args[1:]
    dd = data_dir()
    {"list": cmd_list, "get": cmd_get, "upsert": cmd_upsert, "stats": cmd_stats}[cmd](dd, rest)


if __name__ == "__main__":
    main()
