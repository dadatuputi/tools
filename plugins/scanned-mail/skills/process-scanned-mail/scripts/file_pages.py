#!/usr/bin/env python3
"""Build filed PDFs from pages of scanned PDFs, as a plan says.

Usage: python3 -I file_pages.py plan.json [--mkdir]

plan.json:
{
  "sources": {"A": "/abs/path/img20261018_101500.pdf", ...},
  "documents": [
    {"dest": "/abs/path/records/Financial/2026-10-12 - Example.pdf",
     "pages": [{"src": "A", "page": 1}, {"src": "A", "page": 2, "rotate": 90}]}
  ]
}

"page" counts from 1. "rotate" is a clockwise delta (90, 180, 270) added to
the page's existing /Rotate. Pages are copied, not re-rendered, so each filed
page keeps the scan's own image and content streams.

Refuses to overwrite any existing file. A missing destination folder is an
error unless --mkdir is given. Every destination is checked before anything
is written, so a bad plan writes nothing.
"""
import json
import os
import sys

import pikepdf


def main() -> int:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    mkdir = "--mkdir" in sys.argv[1:]
    if len(args) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    with open(args[0], encoding="utf-8") as fh:
        plan = json.load(fh)

    problems = []
    seen = set()
    for doc in plan["documents"]:
        dest = doc["dest"]
        if not os.path.isabs(dest):
            problems.append(f"not absolute: {dest}")
        if dest in seen:
            problems.append(f"two documents share a destination: {dest}")
        seen.add(dest)
        if os.path.lexists(dest):
            problems.append(f"exists, will not overwrite: {dest}")
        parent = os.path.dirname(dest)
        if not os.path.isdir(parent) and not mkdir:
            problems.append(f"folder missing (use --mkdir if intended): {parent}")
        for p in doc["pages"]:
            if p["src"] not in plan["sources"]:
                problems.append(f"unknown source {p['src']!r} in {dest}")
            if p.get("rotate", 0) % 90:
                problems.append(f"rotate must be a multiple of 90 in {dest}")
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1

    opened = {k: pikepdf.open(v) for k, v in plan["sources"].items()}
    for doc in plan["documents"]:
        dest = doc["dest"]
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        out = pikepdf.new()
        for p in doc["pages"]:
            src = opened[p["src"]]
            out.pages.append(src.pages[p["page"] - 1])
            delta = p.get("rotate", 0)
            if delta:
                page = out.pages[-1]
                page.Rotate = (int(page.obj.get("/Rotate", 0)) + delta) % 360
        tmp = dest + ".partial"
        # Keep every stream's bytes exactly as scanned (no re-encoding).
        out.save(tmp, compress_streams=False,
                 stream_decode_level=pikepdf.StreamDecodeLevel.none,
                 recompress_flate=False)
        if os.path.lexists(dest):  # appeared while we worked
            os.remove(tmp)
            print(f"exists, will not overwrite: {dest}", file=sys.stderr)
            return 1
        os.rename(tmp, dest)
        print(f"wrote {len(doc['pages'])}p  {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
