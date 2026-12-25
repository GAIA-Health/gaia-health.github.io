#!/usr/bin/env python3
"""Rename the brand Veya to Wove in place. No URL, file path, anchor or id moves.

Four independent passes, each re-runnable (a second run changes nothing):

  python3 scripts/rename-veya-to-wove.py name    # Veya / VEYA -> Wove, whole word only
  python3 scripts/rename-veya-to-wove.py links   # https://myveya.com/ -> https://hellowove.com/
  python3 scripts/rename-veya-to-wove.py email   # abby@myveya.com -> abby@wovewomen.com
  python3 scripts/rename-veya-to-wove.py company # Holland Neurotech Inc. -> Wove Inc.
  python3 scripts/rename-veya-to-wove.py check   # compare the working tree with origin/main

Add --write to edit files; without it the pass only prints what it would do.

What the name pass never touches:
  - lowercase "veya" in any form. That covers app.myveya.com, the page slug
    import-mira-inito-readings-veya.html, the #veya anchors and ids, the
    what-is-veya id, the App Store slug and the veya-brand repo path.
  - the dated App Store citations, which name the listing as it was when read.
  - the four meta-refresh redirect stubs, .claude/, tests/ and scripts/.

What the company pass keeps as Holland Neurotech Inc.:
  - App Store citations and "Listing publisher" table rows, because that is
    still the seller name on the store listing.
  - hollandneurotech.com links, the @holland_neuro handles and the bundle id.
Where the company is introduced ("operated by", "built by", "Made by") it
becomes "Wove Inc. (formerly Holland Neurotech Inc.)".
"""
import json
import re
import subprocess
import sys

SKIP_DIRS = (".claude/", "tests/", "scripts/", "node_modules/")
EXTRA_FILES = ["llms.txt", "js/brand.js"]
STUB = re.compile(r'http-equiv="refresh"', re.I)

# Dated citations of the App Store listing under its name at the time, and the
# "formerly" mentions that keep the old name findable. Held out.
CITATIONS = [
    "formerly Veya",
    "called Veya",
    "same as Veya and Go Go Gaia",
    '"alternateName": ["Veya", "Go Go Gaia"]',
    '"Veya: Womens Health Tracker" listing',
    "Veya: Womens Health Tracker, App Store listing",
]
NAME = re.compile(
    "(" + "|".join(re.escape(c) for c in CITATIONS) + ")"
    r"|(?<![A-Za-z])(?:Veya|VEYA)(?![A-Za-z])"
)
NAME_TOKEN = re.compile(r"(?<![A-Za-z])(?:Veya|VEYA|Wove|WOVE)(?![A-Za-z])")

SAMEAS_MYVEYA = re.compile(r'[ \t]*"https://myveya\.com/",\r?\n')
MYVEYA_SITE = re.compile(r"https://myveya\.com/?(?![\w.-])")
OLD_EMAIL, NEW_EMAIL = "abby@myveya.com", "abby@wovewomen.com"

OLD_CO, NEW_CO = "Holland Neurotech Inc.", "Wove Inc."
FORMERLY_CO = f"{NEW_CO} (formerly {OLD_CO})"
CO_HOLD = [
    f"(formerly {OLD_CO})",
    f"listing ({OLD_CO})",
    f"{OLD_CO} Veya: Womens Health Tracker",
    f"{OLD_CO} Wove App Store listing",
    f'</sup></td><td class="text-center">{OLD_CO}</td></tr>',
]
COMPANY = re.compile(
    "(" + "|".join(re.escape(c) for c in CO_HOLD) + ")"
    r"|((?:operated by|built by|Made by) )Holland Neurotech Inc\.((?= [A-Z]|\"))?"
    r"|Holland Neurotech Inc\."
    r"|(?<=<td class=\"text-center\">)Holland Neurotech(?=</td>)"
)

PROTECTED = ["hollandneurotech", "holland_neuro", "app.myveya", "go-go-gaia", "gogogaia", 'id="veya"', "#veya", "what-is-veya",
             "veya-womens-health-tracker", "readings-veya", "veya-brand"]
URL_ATTR = re.compile(r'\b(?:href|src|srcset|action|poster)="([^"]*)"|<loc>([^<]*)</loc>')
LDJSON = re.compile(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', re.S)


def pass_name(text):
    out = NAME.sub(lambda m: m.group(1) if m.group(1) else "Wove", text)
    return out.replace("WHAT Wove SURFACES", "WHAT WOVE SURFACES")


def pass_links(text):
    if "https://hellowove.com/" in text:
        text = SAMEAS_MYVEYA.sub("", text)
    return MYVEYA_SITE.sub("https://hellowove.com/", text)


def pass_email(text):
    return text.replace(OLD_EMAIL, NEW_EMAIL)


def pass_company(text):
    def sub(m):
        if m.group(1):
            return m.group(1)
        if m.group(2):
            return m.group(2) + FORMERLY_CO + ("." if m.group(3) is not None else "")  # the old "Inc." also ended the sentence
        return NEW_CO
    return COMPANY.sub(sub, text)


PASSES = {"name": pass_name, "links": pass_links, "email": pass_email, "company": pass_company}


def files():
    listed = subprocess.run(["git", "ls-files", "*.html"], capture_output=True, text=True).stdout.split("\n")
    return [f for f in listed if f and not f.startswith(SKIP_DIRS)] + EXTRA_FILES


def read(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def run(which, write):
    changed = skipped = 0
    for path in files():
        text = read(path)
        if STUB.search(text):
            skipped += 1
            continue
        new = PASSES[which](text)
        if new != text:
            changed += 1
            if write:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
    print(f"{which}: {'wrote' if write else 'would change'} {changed} files; {skipped} redirect stubs skipped")


def check():
    """Working tree against origin/main: prove only the intended strings moved."""
    problems, url_changes, residue, blocks = [], {}, {}, 0
    for path in files():
        old = subprocess.run(["git", "show", f"origin/main:{path}"], capture_output=True).stdout.decode("utf-8")
        new = read(path)
        if STUB.search(old):
            if old != new:
                problems.append(f"{path}: redirect stub changed")
            continue
        # 1. apart from the link, email and company passes, only name tokens differ
        expect = pass_company(pass_email(pass_links(old)))
        if NAME_TOKEN.split(expect) != NAME_TOKEN.split(new):
            problems.append(f"{path}: something other than the name changed")
        # 2. protected tokens keep their counts
        for token in PROTECTED:
            if old.count(token) != new.count(token):
                problems.append(f"{path}: count of {token!r} changed")
        # 3. every URL-bearing attribute, old against new
        a = [x or y for x, y in URL_ATTR.findall(old)]
        b = [x or y for x, y in URL_ATTR.findall(new)]
        if len(a) != len(b):
            problems.append(f"{path}: number of URLs changed")
        for x, y in zip(a, b):
            if x != y:
                key = re.sub(r"[^/]*go-go-gaia\.com[^ ]*|utm_[^&\"]*", "…", x)[:70] + "  ->  " + y[:60]
                url_changes[key] = url_changes.get(key, 0) + 1
        # 4. JSON-LD still parses and matches the old data with the names mapped
        old_blocks, new_blocks = LDJSON.findall(old), LDJSON.findall(new)
        if len(old_blocks) != len(new_blocks):
            problems.append(f"{path}: number of JSON-LD blocks changed")
        for ob, nb in zip(old_blocks, new_blocks):
            blocks += 1
            try:
                want = json.loads(pass_name(pass_company(pass_email(pass_links(ob)))))
                if json.loads(nb) != want:
                    problems.append(f"{path}: JSON-LD differs from expected")
            except json.JSONDecodeError as err:
                problems.append(f"{path}: JSON-LD does not parse ({err})")
        # 5. what is left of the old name
        for m in re.finditer(r".{0,50}(?:(?<![A-Za-z])(?:Veya|VEYA)(?![A-Za-z])|Holland Neurotech).{0,40}", new):
            residue.setdefault(m.group(0).strip()[:120], []).append(path)
    print(f"JSON-LD blocks checked: {blocks}")
    print(f"URL values that changed ({sum(url_changes.values())}):")
    for key, n in sorted(url_changes.items(), key=lambda kv: -kv[1]):
        print(f"  {n:4d}  {key}")
    print(f"old names still present ({sum(len(v) for v in residue.values())} places):")
    for key, paths in sorted(residue.items(), key=lambda kv: -len(kv[1])):
        print(f"  {len(paths):4d}  {key}")
    print(f"problems: {len(problems)}")
    for p in problems[:40]:
        print("  ", p)
    return 1 if problems else 0


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    if which == "check":
        sys.exit(check())
    if which not in PASSES:
        sys.exit(__doc__)
    run(which, "--write" in sys.argv)
