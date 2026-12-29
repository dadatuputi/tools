#!/usr/bin/env python3
"""Check every filed PDF against the scan pages it came from.

Usage: python3 -I verify.py plan.json

For each document in the plan (same format as file_pages.py) checks:
  - page count matches the plan
  - each page's /Rotate equals the source's /Rotate plus the planned delta
  - SHA-256 of every image XObject's raw stream and of the page's content
    stream(s) equal the source page's (a page that ocr_layer.py gave a text
    layer passes when its images and original streams are unchanged)
  - pdftotext finds words on page 1 (the OCR layer came along) whenever it
    finds words on the source page; a scan saved without OCR passes this
    check with a note. Skipped when pdftotext is not installed.

Prints one line per document and "ALL OK" at the end. Exits 1 on any failure.
Delete nothing unless this prints ALL OK.
"""
import hashlib
import json
import shutil
import subprocess
import sys

import pikepdf


def page_hashes(page):
    content = page.obj.get("/Contents")
    streams = []
    if isinstance(content, pikepdf.Array):
        streams = list(content)
    elif content is not None:
        streams = [content]
    contents = [digest(s) for s in streams]
    imgs = page.get_images() if hasattr(page, "get_images") else page.images
    images = sorted((str(name), digest(x)) for name, x in imgs.items())
    return contents, images


def digest(stream):
    """Hash the stream as stored; if a writer re-encoded it, hash it decoded."""
    try:
        return "raw:" + hashlib.sha256(stream.read_raw_bytes()).hexdigest()
    except Exception:  # noqa: BLE001
        return "dec:" + hashlib.sha256(stream.read_bytes()).hexdigest()


def plain(stream):
    """Decoded bytes, or the stored bytes for filters that are not undone (JPEG scans)."""
    try:
        return stream.read_bytes()
    except pikepdf.PdfError:
        return stream.read_raw_bytes()


def decoded(page):
    content = page.obj.get("/Contents")
    streams = list(content) if isinstance(content, pikepdf.Array) else [content]
    imgs = page.get_images() if hasattr(page, "get_images") else page.images
    return ([hashlib.sha256(plain(s)).hexdigest() for s in streams if s is not None],
            sorted((str(n), hashlib.sha256(plain(x)).hexdigest()) for n, x in imgs.items()))


def rotate_of(page):
    return int(page.obj.get("/Rotate", 0)) % 360


def has_text(path, page=1):
    if not shutil.which("pdftotext"):
        return None
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), path, "-"],
                         capture_output=True, text=True).stdout
    return len(out.split()) > 0


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__, file=sys.stderr)
        return 2
    with open(sys.argv[1], encoding="utf-8") as fh:
        plan = json.load(fh)
    sources = {k: pikepdf.open(v) for k, v in plan["sources"].items()}
    failed = 0
    for doc in plan["documents"]:
        dest = doc["dest"]
        errs = []
        errs_soft = []
        try:
            out = pikepdf.open(dest)
        except Exception as exc:  # noqa: BLE001
            print(f"FAIL  {dest}: cannot open ({exc})")
            failed += 1
            continue
        if len(out.pages) != len(doc["pages"]):
            errs.append(f"{len(out.pages)} pages, plan says {len(doc['pages'])}")
        for i, (p, got) in enumerate(zip(doc["pages"], out.pages), start=1):
            want = sources[p["src"]].pages[p["page"] - 1]
            if rotate_of(got) != (rotate_of(want) + p.get("rotate", 0)) % 360:
                errs.append(f"p{i} rotate {rotate_of(got)}")
            got_c, got_i = page_hashes(got)
            want_c, want_i = page_hashes(want)
            if (got_i == want_i and len(got_c) == len(want_c) + 3
                    and got_c[1:1 + len(want_c)] == want_c):
                # ocr_layer.py wrapped the original streams and added a text layer.
                errs_soft.append(f"p{i} OCR layer added")
                continue
            if (got_c, got_i) != (want_c, want_i):
                # Raw bytes differ: accept only if the decoded bytes match, and say so.
                if decoded(got) == decoded(want):
                    errs_soft.append(f"p{i} re-encoded (decoded bytes match)")
                    continue
                errs.append(f"p{i} streams differ from {p['src']}:{p['page']}")
        text = has_text(dest)
        first = doc["pages"][0]
        source_text = has_text(plan["sources"][first["src"]], first["page"])
        if text is False and source_text:
            errs.append("no text on page 1, but the source page has text")
        elif text is False:
            errs_soft.append("scan has no OCR text")
        if errs:
            failed += 1
            print(f"FAIL  {dest}: " + "; ".join(errs))
        else:
            note = " (pdftotext not installed, text not checked)" if text is None else ""
            if errs_soft:
                note += " [" + "; ".join(errs_soft) + "]"
            print(f"ok    {len(out.pages)}p  {dest}{note}")
    if failed:
        print(f"{failed} FAILED")
        return 1
    print("ALL OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
