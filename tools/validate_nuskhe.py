#!/usr/bin/env python3
"""
Check backend/nuskhe.json before you commit it.

Run from the repo root:      python tools/validate_nuskhe.py

ERRORS are things that break the app or the safety filter. Fix them.
WARNINGS are things that are probably a mistake. Read them and decide.

Exits 0 if there are no errors, 1 if there are.
"""
import json
import os
import re
import sys

try:                                            # so Devanagari prints on Windows
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
NUSKHE = os.path.join(ROOT, "backend", "nuskhe.json")
LAMBDA = os.path.join(ROOT, "backend", "lambda_function.py")
FRONTEND = os.path.join(ROOT, "frontend", "index.html")

TAGS = ["infant", "pregnant", "diabetic", "dairy", "nuts", "gluten", "sesame"]
REQUIRED = ["id", "name", "type", "helps_with", "ingredients", "steps", "avoid_for", "see_doctor_if"]
TYPES = ["remedy", "recipe"]

# If an ingredient mentions the word on the left, the entry probably needs the tag on
# the right. These are hints, not rules - a human decides.
HINTS = [
    (["honey", "shahad"],                                   ["infant", "diabetic"]),
    (["sugar", "cheeni", "jaggery", "gur", "gud"],          ["diabetic"]),
    (["milk", "doodh", "ghee", "curd", "dahi", "paneer",
      "malai", "butter", "khoya", "cream"],                 ["dairy"]),
    (["almond", "badam", "cashew", "kaju", "pista",
      "walnut", "akhrot", "peanut", "nut"],                 ["nuts"]),
    (["wheat", "atta", "maida", "gehu", "suji", "semolina"], ["gluten"]),
    (["sesame", "til"],                                     ["sesame"]),
]

# Flours and pastes that are NOT wheat. Blanked out before the hints run, so
# "makki atta" (corn) does not get flagged as gluten.
NOT_WHEAT = [
    "makki atta", "makki flour", "makki ka atta", "corn flour", "cornflour",
    "besan", "gram flour", "rice flour", "chawal ka atta", "jowar", "bajra",
    "ragi", "almond flour", "badam atta", "singhara atta", "kuttu atta",
]

errors, warnings = [], []


def err(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


def check_tag_lists_agree():
    """The same 7 tags must exist in the backend and the frontend, or filtering breaks."""
    try:
        src = open(LAMBDA, encoding="utf-8").read()
        block = re.search(r"SAFETY_REASONS\s*=\s*\{(.*?)\}", src, re.S)
        found = re.findall(r'"([a-z]+)"\s*:', block.group(1)) if block else []
        if found and sorted(found) != sorted(TAGS):
            err("backend SAFETY_REASONS tags %s do not match %s" % (sorted(found), sorted(TAGS)))
    except Exception as e:
        warn("could not check backend tags: %s" % e)
    try:
        html = open(FRONTEND, encoding="utf-8").read()
        block = re.search(r"const TAGS = \[(.*?)\];", html, re.S)
        found = re.findall(r'\["([a-z]+)",', block.group(1)) if block else []
        if found and sorted(found) != sorted(TAGS):
            err("frontend TAGS %s do not match %s" % (sorted(found), sorted(TAGS)))
    except Exception as e:
        warn("could not check frontend tags: %s" % e)


def check_entry(i, item, seen_ids, seen_names):
    where = "entry %d" % (i + 1)
    if not isinstance(item, dict):
        err("%s is not an object" % where)
        return
    where = "%s (%s)" % (where, item.get("id") or item.get("name") or "no id")

    for field in REQUIRED:
        if field not in item:
            err("%s is missing the field '%s'" % (where, field))

    eid = item.get("id", "")
    if eid:
        if not re.fullmatch(r"[a-z0-9-]+", eid):
            err("%s id must be lowercase letters, numbers and hyphens only" % where)
        if eid in seen_ids:
            err("%s duplicate id '%s' - the AI picks entries by id, so one would be unreachable" % (where, eid))
        seen_ids.add(eid)

    name = str(item.get("name", "")).strip()
    if not name:
        err("%s needs a name" % where)
    elif name.lower() in seen_names:
        warn("%s name '%s' is already used" % (where, name))
    else:
        seen_names.add(name.lower())

    if item.get("type") not in TYPES:
        err("%s type must be one of %s" % (where, TYPES))

    if not item.get("helps_with"):
        err("%s has no helps_with keywords - the AI will never match it" % where)
    elif len(item["helps_with"]) < 3:
        warn("%s has only %d helps_with keywords - add Hinglish spellings too (khansi, sardi)"
             % (where, len(item["helps_with"])))

    if not item.get("steps"):
        err("%s has no steps" % where)
    if item.get("type") == "recipe" and not item.get("ingredients"):
        warn("%s is a recipe with no ingredients" % where)

    if not str(item.get("see_doctor_if", "")).strip():
        err("%s has an empty see_doctor_if - every card must carry a safety line" % where)

    for t in item.get("avoid_for", []) or []:
        if t not in TAGS:
            err("%s has unknown avoid_for tag '%s' - it will be silently ignored. Use: %s"
                % (where, t, ", ".join(TAGS)))

    # ingredient hints
    blob = " ".join(str(x).lower() for x in item.get("ingredients", []) or [])
    for phrase in NOT_WHEAT:
        blob = blob.replace(phrase, " ")
    have = set(item.get("avoid_for", []) or [])
    for words, needed in HINTS:
        if any(re.search(r"\b" + w, blob) for w in words):
            for tag in needed:
                if tag not in have:
                    warn("%s mentions %s but is not tagged '%s' - should it be?"
                         % (where, "/".join(words[:2]), tag))


def main():
    try:
        data = json.load(open(NUSKHE, encoding="utf-8"))
    except FileNotFoundError:
        print("ERROR: cannot find %s" % NUSKHE)
        return 1
    except json.JSONDecodeError as e:
        print("ERROR: nuskhe.json is not valid JSON - line %d, column %d: %s" % (e.lineno, e.colno, e.msg))
        print("       A missing comma or an extra comma after the last item is the usual cause.")
        return 1

    if not isinstance(data, list):
        print("ERROR: nuskhe.json must be a list of entries")
        return 1

    check_tag_lists_agree()
    seen_ids, seen_names = set(), set()
    for i, item in enumerate(data):
        check_entry(i, item, seen_ids, seen_names)

    for m in errors:
        print("[ERROR] " + m)
    for m in warnings:
        print("[WARN ] " + m)

    remedies = sum(1 for i in data if isinstance(i, dict) and i.get("type") == "remedy")
    recipes = sum(1 for i in data if isinstance(i, dict) and i.get("type") == "recipe")
    print("\n%d entries: %d remedies, %d recipes" % (len(data), remedies, recipes))
    print("%d errors, %d warnings" % (len(errors), len(warnings)))
    if errors:
        print("\nFix the errors before committing.")
        return 1
    print("\nAll good. Remember to update the counts in README.md and SUBMISSION.md.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
