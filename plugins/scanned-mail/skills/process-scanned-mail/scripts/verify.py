#!/usr/bin/env python3
"""Check every filed PDF against the scan pages it came from.

Usage: python3 -I verify.py plan.json

plan.json:
{
  "sources": {"A": "/abs/path/img20261018_101500.pdf", ...},
  "documents": [
    {"dest": "/abs/path/records/Financial/2026-10-12 - Example.pdf",
     "pages": [{"src": "A", "page": 1}, {"src": "A", "page": 2, "rotate": 90}]}
  ],
  "dropped": [{"src": "A", "page": 3}]
}

"page" counts from 1. "rotate" is a clockwise delta (90, 180, 270) added to
the page's existing /Rotate. "dropped" names the pages that are filed nowhere
(blank backs, discards).

It checks that the plan files at least one document and that every source page
is either filed or listed as dropped. For each document it checks:
  - page count matches the plan
  - the filed file is not one of the scans
  - each page has the source page's size and crop
  - each page's images are the source page's, byte for byte as stored, so the
    scan was not re-encoded
  - each page renders (pdftoppm) pixel for pixel like the source page with the
    planned rotation, so nothing visible was added, covered or lost
  - each page whose source has text still has the same words; a scan saved
    without OCR passes with a note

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


def size_of(page):
    return ([float(v) for v in page.mediabox], [float(v) for v in page.cropbox],
            float(page.obj.get("/UserUnit", 1)))


def render(path, number, tmp):
    """Page `number` of the file as it is shown, crop box and layers applied."""
    base = os.path.join(tmp, "shot")
    subprocess.run(["pdftoppm", "-cropbox", "-r", "150", "-f", str(number), "-l", str(number),
                    "-singlefile", path, base], check=True, capture_output=True)
    with open(base + ".ppm", "rb") as fh:
        return fh.read()


def turned_page(page, rotate, tmp):
    """A one-page copy of a source page with /Rotate set to `rotate`."""
    one = pikepdf.new()
    one.pages.append(page)
    one.pages[0].Rotate = rotate
    path = os.path.join(tmp, "source.pdf")
    one.save(path)
    return path


def words(path, number):
    out = subprocess.run(["pdftotext", "-f", str(number), "-l", str(number), path, "-"],
                         capture_output=True, text=True, check=True).stdout
    return out.split()


def load(path):
    """Open a PDF, without the images its pages list but never draw (qpdf drops those)."""
    pdf = pikepdf.open(path)
    pdf.remove_unreferenced_resources()
    return pdf


def check(doc, sources, paths, tmp):
    dest = doc["dest"]
    errs, notes = [], []
    if any(os.path.samefile(dest, path) for path in paths.values()):
        errs.append("destination is one of the scans")
    out = load(dest)
    if len(out.pages) != len(doc["pages"]):
        errs.append(f"{len(out.pages)} pages, plan says {len(doc['pages'])}")
    for i, (p, got) in enumerate(zip(doc["pages"], out.pages), start=1):
        source, number = paths[p["src"]], p["page"]
        if number < 1:
            raise ValueError("pages count from 1")
        want = sources[p["src"]].pages[number - 1]
        turned = (rotate_of(want) + p.get("rotate", 0)) % 360
        before = words(source, number)
        if not before:
            notes.append(f"p{i} scan has no OCR text")
        if rotate_of(got) != turned:
            errs.append(f"p{i} rotate {rotate_of(got)}, plan says {turned}")
        elif size_of(got) != size_of(want):
            errs.append(f"p{i} page size or crop differs from {p['src']}:{number}")
        elif images(got) != images(want):
            errs.append(f"p{i} images differ from {p['src']}:{number}")
        elif render(dest, i, tmp) != render(turned_page(want, turned, tmp), 1, tmp):
            errs.append(f"p{i} looks different from {p['src']}:{number}")
        elif before and words(dest, i) != before:
            errs.append(f"p{i} text differs from {p['src']}:{number}")
    return errs, notes, len(out.pages)


def unaccounted(plan, sources):
    """Source pages the plan neither files nor drops."""
    listed = [p for doc in plan["documents"] for p in doc["pages"]] + plan.get("dropped", [])
    named = {(p["src"], p["page"]) for p in listed}
    return [f"{key}:{n}" for key, pdf in sources.items()
            for n in range(1, len(pdf.pages) + 1) if (key, n) not in named]


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as fh:
        plan = json.load(fh)
    sources = {k: load(v) for k, v in plan["sources"].items()}
    failed = 0
    if not plan["documents"]:
        print("FAIL  the plan files no documents")
        failed += 1
    missing = unaccounted(plan, sources)
    if missing:
        print("FAIL  pages neither filed nor dropped: " + ", ".join(missing))
        failed += 1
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
