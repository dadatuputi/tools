#!/usr/bin/env python3
"""Add an invisible OCR text layer to filed PDFs whose pages have no text.

Usage: python3 -I ocr_layer.py [--lang eng] [--dpi 300] file.pdf [file.pdf ...]

Run it after verify.py has passed, on the filed copies, never on the scans.
For each page where pdftotext finds no words, it renders the page as shown
(rotation applied), runs tesseract to get a text-only PDF, and draws that
text invisibly over the page. The page's original image and content streams
are kept byte for byte: the text goes in a new content stream appended after
them, with the originals wrapped in q/Q so their graphics state can't leak.

Before replacing a file it checks that every image stream and every original
content stream is unchanged, and that each OCR'd page now has text. It
replaces the file only if all checks pass. Pages that already have text are
left alone. Needs pdftotext, pdftoppm, tesseract and pikepdf.

Adding text can break a scanner's PDF/A conformance claim; the claim is left
in the metadata, so validate separately if PDF/A matters.
"""
import hashlib
import os
import subprocess
import sys
import tempfile

import pikepdf


def words(path, page):
    out = subprocess.run(["pdftotext", "-f", str(page), "-l", str(page), path, "-"],
                         capture_output=True, text=True, check=True).stdout
    return len(out.split())


def raw_hashes(page):
    content = page.obj.get("/Contents")
    streams = list(content) if isinstance(content, pikepdf.Array) else [content]
    imgs = page.get_images() if hasattr(page, "get_images") else page.images
    return ([hashlib.sha256(s.read_raw_bytes()).hexdigest() for s in streams if s is not None],
            sorted((str(n), hashlib.sha256(x.read_raw_bytes()).hexdigest())
                   for n, x in imgs.items()))


def ocr_page(pdf, page, src_path, index, lang, dpi, tmp):
    base = os.path.join(tmp, f"p{index}")
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(index), "-l", str(index),
                    "-singlefile", "-png", src_path, base], check=True)
    subprocess.run(["tesseract", base + ".png", base, "-l", lang,
                    "-c", "textonly_pdf=1", "--dpi", str(dpi), "pdf"],
                   check=True, capture_output=True)
    text_pdf = pikepdf.open(base + ".pdf")
    formx = pdf.copy_foreign(text_pdf.pages[0].as_form_xobject())
    name = page.add_resource(formx, pikepdf.Name.XObject, prefix="OCR")
    # Placement undoes the page's /Rotate, so text rendered from the upright
    # view lands on the upright view.
    cm = page.calc_form_xobject_placement(formx, name, pikepdf.Rectangle(page.cropbox),
                                          invert_transformations=True)
    content = page.obj.get("/Contents")
    originals = list(content) if isinstance(content, pikepdf.Array) else [content]
    page.obj.Contents = pikepdf.Array(
        [pdf.make_stream(b"q\n"), *originals, pdf.make_stream(b"Q\n"),
         pdf.make_stream(b"q\n" + bytes(cm) + b"\nQ\n")])


def process(path, lang, dpi):
    pdf = pikepdf.open(path)
    targets = [i for i in range(1, len(pdf.pages) + 1) if words(path, i) == 0]
    if not targets:
        print(f"skip  {path}: every page already has text")
        return True
    before = {i: raw_hashes(pdf.pages[i - 1]) for i in targets}
    with tempfile.TemporaryDirectory() as tmp:
        for i in targets:
            ocr_page(pdf, pdf.pages[i - 1], path, i, lang, dpi, tmp)
        out = path + ".ocr-partial"
        pdf.save(out, compress_streams=False,
                 stream_decode_level=pikepdf.StreamDecodeLevel.none,
                 recompress_flate=False)
    check = pikepdf.open(out)
    errs = []
    for i in targets:
        streams, images = raw_hashes(check.pages[i - 1])
        old_streams, old_images = before[i]
        if images != old_images:
            errs.append(f"p{i} images changed")
        if streams[1:1 + len(old_streams)] != old_streams:
            errs.append(f"p{i} original content streams changed")
        if words(out, i) == 0:
            errs.append(f"p{i} still has no text (tesseract found none)")
    check.close()
    pdf.close()
    if errs:
        os.remove(out)
        print(f"FAIL  {path}: " + "; ".join(errs) + " (file left unchanged)")
        return False
    os.replace(out, path)
    print(f"ok    {path}: OCR text added to page(s) {', '.join(map(str, targets))}")
    return True


def main() -> int:
    args, lang, dpi = [], "eng", 300
    it = iter(sys.argv[1:])
    for a in it:
        if a == "--lang":
            lang = next(it)
        elif a == "--dpi":
            dpi = int(next(it))
        else:
            args.append(a)
    if not args:
        print(__doc__, file=sys.stderr)
        return 2
    results = [process(p, lang, dpi) for p in args]
    print("ALL OK" if all(results) else f"{results.count(False)} FAILED")
    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
