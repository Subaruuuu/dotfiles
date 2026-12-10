"""Filter `brew bundle dump` output: stdin -> stdout.

    python3 brewfile_filter.py Brewfile.exclude < dumped > Brewfile

Drops:
  * every `npm "..."` entry (node is managed by nvm, see scripts/node.sh)
  * every entry listed in the exclude file, one `<type> <name>` per line,
    e.g. `brew node`, `cask warp`, `tap homebrew/services`
  * the description comment brew writes right above a dropped entry
"""
import re
import sys

ENTRY = re.compile(r'^(tap|brew|cask|vscode|mas|npm|go|cargo|uv|whalebrew)\s+"([^"]+)"')


def load_exclude(path):
    excluded = set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.split("#", 1)[0].strip()
            if not line:
                continue
            kind, name = line.split(None, 1)
            excluded.add((kind, name.strip()))
    return excluded


def main():
    excluded = load_exclude(sys.argv[1])
    out = []
    for line in sys.stdin.read().splitlines():
        m = ENTRY.match(line)
        if m and (m.group(1) == "npm" or (m.group(1), m.group(2)) in excluded):
            if out and out[-1].startswith("#") and out[-1] != "#":
                out.pop()
            continue
        out.append(line)
    sys.stdout.write("\n".join(out) + "\n" if out else "")


if __name__ == "__main__":
    main()
