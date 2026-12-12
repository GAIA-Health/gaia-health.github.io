#!/usr/bin/env python3
"""Add https://hellowove.com/ to the sameAs of this site's own Organization
entity in every page's JSON-LD. Re-runnable: pages that already have it are
left alone.

  python3 scripts/add-wove-sameas.py          # dry run, prints counts
  python3 scripts/add-wove-sameas.py --write  # edit files in place

Each JSON-LD block is parsed to find the right sameAs array, the URL is
inserted as text so nothing else in the block is reformatted, and the result
is re-parsed and compared with the expected structure before it is written.
"""
import json
import re
import subprocess
import sys

WOVE = "https://hellowove.com/"
OWN_NAMES = {"Holland Neurotech Inc.", "Wove Inc.", "Wove", "Veya", "VEYA", "Go Go Gaia"}
SKIP_DIRS = (".claude/", "tests/", "node_modules/")
BLOCK = re.compile(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)
STUB = re.compile(r'http-equiv="refresh"', re.I)
SAMEAS = re.compile(r'"sameAs"\s*:\s*\[(\s*)')


def is_own_org(node):
    types = node.get("@type")
    types = types if isinstance(types, list) else [types]
    if "Organization" not in types:
        return False
    return node.get("name") in OWN_NAMES or str(node.get("@id", "")).endswith("#organization")


def sameas_nodes(node, out):
    """Every dict holding a sameAs key, in document order."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "sameAs":
                out.append(node)
            sameas_nodes(value, out)
    elif isinstance(node, list):
        for item in node:
            sameas_nodes(item, out)
    return out


def patch_block(body, report):
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        report["unparseable"] += 1
        return body
    nodes = sameas_nodes(data, [])
    hits = list(SAMEAS.finditer(body))
    if len(nodes) != len(hits):
        report["mismatch"] += 1
        return body
    new, offset = body, 0
    for node, hit in zip(nodes, hits):
        if not is_own_org(node):
            if "Organization" in str(node.get("@type")):
                report["other_orgs"].add(str(node.get("name")))
            continue
        if not isinstance(node["sameAs"], list) or WOVE in node["sameAs"]:
            report["already"] += 1
            continue
        insert = json.dumps(WOVE) + "," + (hit.group(1) or "")
        at = hit.end() + offset
        new = new[:at] + insert + new[at:]
        offset += len(insert)
        node["sameAs"].insert(0, WOVE)
        report["arrays"] += 1
    if new != body and json.loads(new) != data:
        raise SystemExit("post-edit JSON does not match expected structure")
    return new


def main():
    write = "--write" in sys.argv
    files = subprocess.run(["git", "ls-files", "*.html"], capture_output=True, text=True).stdout.split("\n")
    files = [f for f in files if f and not f.startswith(SKIP_DIRS)]
    report = {"unparseable": 0, "mismatch": 0, "already": 0, "arrays": 0, "other_orgs": set()}
    changed = []
    for path in files:
        with open(path, encoding="utf-8", newline="") as fh:
            text = fh.read()
        if STUB.search(text):  # meta-refresh redirect stubs stay exactly as they are
            continue
        new = BLOCK.sub(lambda m: m.group(1) + patch_block(m.group(2), report) + m.group(3), text)
        if new != text:
            changed.append(path)
            if write:
                with open(path, "w", encoding="utf-8", newline="") as fh:
                    fh.write(new)
    print(f"{'wrote' if write else 'would change'} {len(changed)} of {len(files)} pages, {report['arrays']} sameAs arrays")
    print(f"already linked: {report['already']}; unparseable blocks skipped: {report['unparseable']}; "
          f"blocks skipped on count mismatch: {report['mismatch']}")
    if report["other_orgs"]:
        print("other organisations with sameAs left alone:", sorted(report["other_orgs"]))


if __name__ == "__main__":
    main()
