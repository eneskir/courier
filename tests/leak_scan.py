"""Scan every tracked file for credential files, real-looking keys, email addresses and local user paths.

Development tool, run in CI as a second gate: a commit made in the web editor or on a machine without a
local scan is caught here. A JPEG may hold nothing but the picture: no camera data, place, comment or attached bytes. Scanning no file is a failure too, since "clean" over nothing proves nothing.

    python tests/leak_scan.py

Exit code: 0 clean, 1 findings, 2 nothing to scan or git could not be read.
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CREDENTIAL_FILES = re.compile(r"(^|/)(\.env(\..*)?|\.?credentials\.json|\.git-credentials|\.npmrc|\.pypirc|\.netrc|\.dev\.vars"
                              r"|key\.properties|id_(rsa|ed25519|ecdsa)|[^/]*\.(pem|key|p12|pfx|ppk|jks|keystore|kdbx))$", re.I)

PATTERNS = {
    "private key": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})"),
    "AWS key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "Google key": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "Slack token": re.compile(r"\bxox[abcdeoprs]-[A-Za-z0-9\-]{10,}\b"),
    "API key": re.compile(r"\bsk-[A-Za-z0-9_\-]{20,}\b"),
    "email address": re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
    "local user path": re.compile(r"(?i)(?<![A-Za-z0-9])(?:[A-Z]:[\\/]+Users[\\/]+|/(?:home|Users)/)(?!you\b)"
                                  r"[^\\/\s\"'`]+"),
}
ALLOWED = {"email address": re.compile(r"@users\.noreply\.github\.com$|^noreply@anthropic\.com$|@example\.com$")}


def scan_text(text):
    """(line number, kind) of every finding; the matched text is never returned, since logs are public."""
    return [(number, kind) for number, line in enumerate(text.splitlines(), 1)
            for kind, pattern in PATTERNS.items() for match in pattern.finditer(line)
            if not (kind in ALLOWED and ALLOWED[kind].search(match.group()))]


def only_a_picture(data):
    """A JPEG whose every segment is needed to draw it, with nothing behind its end."""
    at = 2
    while data[:2] == b"\xff\xd8" and data[at:at + 1] == b"\xff":
        marker = data[at + 1:at + 2]
        if marker == b"\xd9":
            return at + 2 == len(data)
        size = int.from_bytes(data[at + 2:at + 4], "big")
        if marker not in b"\xc0\xc2\xc4\xda\xdb\xdd" and not (marker == b"\xe0" and size == 16):
            return False
        at += 2 + size
        if marker == b"\xda":  # the picture itself runs up to the next marker
            following = re.compile(rb"\xff[^\x00\xd0-\xd7]", re.S).search(data, at)
            at = following.start() if following else len(data)
    return False


def scan(root, names):
    findings = []
    for name in names:
        if CREDENTIAL_FILES.search(name):
            findings.append((name, 0, "credential file"))
            continue
        if name.endswith(".jpg"):
            if not only_a_picture((root / name).read_bytes()):
                findings.append((name, 0, "more than a picture"))
            continue
        try:
            text = (root / name).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            findings.append((name, 0, "not UTF-8"))
            continue
        findings += [(name, number, kind) for number, kind in scan_text(text)]
    return findings


def main():
    listed = subprocess.run([shutil.which("git"), "-C", str(ROOT), "ls-files", "-z"], capture_output=True)
    names = [name for name in listed.stdout.decode("utf-8").split("\0") if name]
    if listed.returncode or not names:
        print("no tracked files to scan", file=sys.stderr)
        return 2
    findings = scan(ROOT, names)
    for name, number, kind in findings:
        print(f"{name}:{number}: {kind}")
    print(f"scanned {len(names)} files, {len(findings)} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
