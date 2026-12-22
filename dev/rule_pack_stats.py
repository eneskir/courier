"""Measure the rule pack and scan it for text that must not ship.

Development tool. Prints bytes per rule file, the index bytes and the total, then scans `rules/`
for em dashes, NUL bytes, Turkish letters, and personal words. Personal words are kept only as
hashes in the file RULE_PACK_PERSONAL_HASHES names, kept outside the repository (short hashes of
common words can be guessed back): the first 16 hex digits of SHA-256 of the lowercased word.
Usage:
  python dev/rule_pack_stats.py                       print sizes and findings; exit 1 on a finding
  python dev/rule_pack_stats.py --make-hashes FILE    rewrite the hash list from a word list
A word list has one word per line; `#` starts a comment and a leading `=` is ignored.
"""

import argparse
import hashlib
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "rules"
INDEX = "INDEX.md"
HASHES = Path(os.environ["RULE_PACK_PERSONAL_HASHES"]) if os.environ.get("RULE_PACK_PERSONAL_HASHES") else None
EM_DASH = "\u2014"
TURKISH = set("\u00e7\u011f\u0131\u00f6\u015f\u00fc\u00c7\u011e\u0130\u00d6\u015e\u00dc")
ASCII_FOLD = str.maketrans("\u00e7\u011f\u0131\u00f6\u015f\u00fc", "cgiosu")
WORD = re.compile(r"[^\W\d_]+")


def word_hash(word):
    return hashlib.sha256(word.lower().encode("utf-8")).hexdigest()[:16]


def read_hashes(path=HASHES):
    if path is None or not path.exists():
        return None
    lines = (line.split("#")[0].strip() for line in path.read_text(encoding="utf-8").splitlines())
    return {line for line in lines if line}


def rule_files(rules=RULES):
    return sorted(rules.glob("*.md"))


def sizes(rules=RULES):
    files = {path.name: path.stat().st_size for path in rule_files(rules)}
    return files, files.get(INDEX, 0), sum(files.values())


def scan(rules=RULES, hashes=None):
    findings = []
    for path in rule_files(rules):
        data = path.read_bytes()
        if b"\x00" in data:
            findings.append((path.name, 0, "NUL byte"))
        for number, line in enumerate(data.decode("utf-8").splitlines(), 1):
            if EM_DASH in line:
                findings.append((path.name, number, "em dash"))
            if TURKISH & set(line):
                findings.append((path.name, number, "Turkish letter"))
            if hashes:
                for word in WORD.findall(line):
                    if word_hash(word) in hashes:
                        findings.append((path.name, number, "personal word " + word_hash(word)))
    return findings


def make_hashes(words_file, out=HASHES):
    if out is None:
        raise SystemExit("set RULE_PACK_PERSONAL_HASHES to the hash file, outside the repository")
    hashes = set()
    for line in Path(words_file).read_text(encoding="utf-8").splitlines():
        word = line.split("#")[0].strip().lstrip("=").strip()
        if word:
            lowered = word.replace("\u0130", "i").lower()
            hashes.update(word_hash(variant) for variant in (lowered, lowered.translate(ASCII_FOLD)))
    header = "# First 16 hex of SHA-256 of a lowercased personal word. Regenerate with --make-hashes.\n"
    out.write_text(header + "".join(h + "\n" for h in sorted(hashes)), encoding="utf-8")
    return len(hashes)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--make-hashes", metavar="FILE")
    args = parser.parse_args()
    if args.make_hashes:
        print(f"{make_hashes(args.make_hashes)} hashes written to {HASHES}")
        return 0
    files, index, total = sizes()
    for name, size in files.items():
        print(f"{size:7d}  {name}")
    print(f"index {index} bytes, total {total} bytes (~{total // 4} tokens at 4 bytes per token)")
    hashes = read_hashes()
    findings = scan(hashes=hashes)
    if hashes is None:
        print("personal word scan skipped: no hash list")
    for name, number, kind in findings:
        print(f"{name}:{number}: {kind}")
    print(f"{len(findings)} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
