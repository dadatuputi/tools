#!/usr/bin/env python3
"""Check every filed PDF against the scan pages it came from.

Usage: python3 -I verify.py plan.json

plan.json:
{
  "sources": {"A": "/abs/path/img20261018_101500.pdf", ...},
  "documents": [
    {"dest": "/abs/path/records/Financial/2026-10-12 - Example.pdf",
     "pages": [{"src": "A", "page": 1}, {"src": "A", "page": 2, "rotate": 90}]}
  ]
}

"page" counts from 1. "rotate" is a clockwise delta (90, 180, 270) added to
the page's existing /Rotate.

For each document it checks:
  - page count matches the plan
  - each page's images are the source page's, byte for byte as stored, so the
    scan was not re-encoded
  - each page renders (pdftoppm) pixel for pixel like the source page with the
    planned rotation, so nothing was added, covered or lost. Invisible OCR
    text does not change the rendering.
  - pdftotext finds words on page 1 whenever it finds words on the source
    page; a scan saved without OCR passes with a note

Prints one line per document and "ALL OK" at the end. Exits 1 on any failure.
Delete nothing unless this prints ALL OK.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile

import pikepdf


def images(page):
    found = page.get_images() if hasattr(page, "get_images") else page.images
    return sorted(hashlib.sha256(x.read_raw_bytes()).hexdigest() for x in found.values())


def rotate_of(page):
    return int(page.obj.get("/Rotate", 0)) % 360


def render(page, rotate, tmp):
    """The page as a viewer shows it with /Rotate set to `rotate`."""
    one = pikepdf.new()
    one.pages.append(page)
    one.pages[0].Rotate = rotate
    path = os.path.join(tmp, "page")
    one.save(path + ".pdf")
    subprocess.run(["pdftoppm", "-r", "150", "-singlefile", path + ".pdf", path],
                   check=True, capture_output=True)
    with open(path + ".ppm", "rb") as fh:
        return fh.read()


def has_text(path, page=1):
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), path, "-"],
                         capture_output=True, text=True, check=True).stdout
    return len(out.split()) > 0


def check(doc, sources, paths, tmp):
    dest = doc["dest"]
    out = pikepdf.open(dest)
    errs, notes = [], []
    if len(out.pages) != len(doc["pages"]):
        errs.append(f"{len(out.pages)} pages, plan says {len(doc['pages'])}")
    for i, (p, got) in enumerate(zip(doc["pages"], out.pages), start=1):
        want = sources[p["src"]].pages[p["page"] - 1]
        turned = (rotate_of(want) + p.get("rotate", 0)) % 360
        if rotate_of(got) != turned:
            errs.append(f"p{i} rotate {rotate_of(got)}, plan says {turned}")
        elif images(got) != images(want):
            errs.append(f"p{i} images differ from {p['src']}:{p['page']}")
        elif render(got, turned, tmp) != render(want, turned, tmp):
            errs.append(f"p{i} looks different from {p['src']}:{p['page']}")
    first = doc["pages"][0]
    if not has_text(dest):
        if has_text(paths[first["src"]], first["page"]):
            errs.append("no text on page 1, but the source page has text")
        else:
            notes.append("scan has no OCR text")
    return errs, notes, len(out.pages)


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as fh:
        plan = json.load(fh)
    sources = {k: pikepdf.open(v) for k, v in plan["sources"].items()}
    failed = 0
    seen = set()
    with tempfile.TemporaryDirectory() as tmp:
        for doc in plan["documents"]:
            dest = doc["dest"]
            try:
                errs, notes, pages = check(doc, sources, plan["sources"], tmp)
            except Exception as exc:  # noqa: BLE001 - any doubt is a FAIL
                errs, notes, pages = [f"cannot check ({exc})"], [], 0
            if dest in seen:
                errs.append("two documents in the plan share this destination")
            seen.add(dest)
            if errs:
                failed += 1
                print(f"FAIL  {dest}: " + "; ".join(errs))
            else:
                note = " [" + "; ".join(notes) + "]" if notes else ""
                print(f"ok    {pages}p  {dest}{note}")
    if failed:
        print(f"{failed} FAILED")
        return 1
    print("ALL OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
