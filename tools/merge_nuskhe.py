#!/usr/bin/env python3
"""
Merge docs/draft-nuskhe-additions.json into backend/nuskhe.json, then validate.

Run from the repo root:

    python tools/merge_nuskhe.py --dry-run        see what would happen
    python tools/merge_nuskhe.py                  merge everything new
    python tools/merge_nuskhe.py --skip gud-adrak,makhana-kheer
    python tools/merge_nuskhe.py --only til-gud-laddu,bajre-ki-roti

Safe to run twice: entries whose id is already in the library are skipped.
The old library is backed up to backend/nuskhe.json.bak before anything is written,
and restored automatically if the merged result fails validation.
"""
import argparse
import json
import os
import shutil
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LIBRARY = os.path.join(ROOT, "backend", "nuskhe.json")
DRAFT = os.path.join(ROOT, "docs", "draft-nuskhe-additions.json")
BACKUP = LIBRARY + ".bak"

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_nuskhe  # noqa: E402


def load(path, what):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        print("ERROR: cannot find %s" % path)
        return None
    except json.JSONDecodeError as e:
        print("ERROR: %s is not valid JSON - line %d, column %d: %s" % (what, e.lineno, e.colno, e.msg))
        return None
    if not isinstance(data, list):
        print("ERROR: %s must be a list of entries" % what)
        return None
    return data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true", help="show what would happen, change nothing")
    ap.add_argument("--only", default="", help="comma separated ids to add, ignore the rest")
    ap.add_argument("--skip", default="", help="comma separated ids to leave out")
    args = ap.parse_args()

    only = {s.strip() for s in args.only.split(",") if s.strip()}
    skip = {s.strip() for s in args.skip.split(",") if s.strip()}

    library = load(LIBRARY, "nuskhe.json")
    draft = load(DRAFT, "draft-nuskhe-additions.json")
    if library is None or draft is None:
        return 1

    have = {i.get("id") for i in library if isinstance(i, dict)}
    adding, already, excluded = [], [], []
    for item in draft:
        eid = item.get("id") if isinstance(item, dict) else None
        if not eid:
            print("ERROR: a draft entry has no id")
            return 1
        if eid in have:
            already.append(eid)
        elif only and eid not in only:
            excluded.append(eid)
        elif eid in skip:
            excluded.append(eid)
        else:
            adding.append(item)
            have.add(eid)

    unknown = (only | skip) - {i.get("id") for i in draft if isinstance(i, dict)}
    for eid in sorted(unknown):
        print("WARNING: '%s' is not an id in the draft file - check the spelling" % eid)

    for eid in already:
        print("  already in the library, skipping: %s" % eid)
    for eid in excluded:
        print("  excluded by --only/--skip:        %s" % eid)
    for item in adding:
        print("  adding:                           %s" % item["id"])

    if not adding:
        print("\nNothing to add.")
        return 0

    print("\n%d entries to add, %d -> %d total" % (len(adding), len(library), len(library) + len(adding)))

    if args.dry_run:
        print("Dry run, nothing written. Run again without --dry-run to apply.")
        return 0

    shutil.copyfile(LIBRARY, BACKUP)
    print("Backed up the old library to %s" % os.path.relpath(BACKUP, ROOT))

    merged = library + adding
    with open(LIBRARY, "w", encoding="utf-8", newline="\n") as f:
        json.dump(merged, f, indent=2, ensure_ascii=False)
        f.write("\n")

    print("\n--- validating ---")
    if validate_nuskhe.main() != 0:
        shutil.copyfile(BACKUP, LIBRARY)
        print("\nValidation failed, so the merge was undone. Your library is unchanged.")
        print("Fix the draft entries listed above, then run this again.")
        return 1

    print("\nMerged. Now update the entry counts in README.md and SUBMISSION.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
