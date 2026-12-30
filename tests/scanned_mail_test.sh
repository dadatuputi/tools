#!/usr/bin/env bash
# Runs the scanned-mail skill's build, verify and OCR commands on a made-up scan.
# Needs qpdf, ocrmypdf, poppler and Python with pikepdf and Pillow.
set -euo pipefail

verify=$(cd "$(dirname "$0")/.." && pwd)/plugins/scanned-mail/skills/process-scanned-mail/scripts/verify.py
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"

python3 - <<'PY'
from PIL import Image, ImageDraw, ImageFont
pages = []
for i in (1, 2, 3):
    im = Image.new("RGB", (1700, 2200), "white")
    draw = ImageDraw.Draw(im)
    for n in range(8):
        draw.text((150, 200 + n * 120), f"Account statement page {i} line {n}",
                  fill="black", font=ImageFont.load_default(size=56))
    pages.append(im)
pages[0].save("scan.pdf", save_all=True, append_images=pages[1:], resolution=200)
PY
cat > plan.json <<PLAN
{"sources": {"A": "$tmp/scan.pdf"},
 "documents": [{"dest": "$tmp/filed.pdf",
   "pages": [{"src": "A", "page": 2, "rotate": 90}, {"src": "A", "page": 3}]}]}
PLAN

build() { # build <output> <pages>
  qpdf --empty --compress-streams=n --decode-level=none --pages scan.pdf "$2" -- --rotate=+90:1 "$1"
}
must_pass() { python3 -I "$verify" plan.json || { echo "FAILED: $1"; exit 1; }; }
must_fail() { if python3 -I "$verify" plan.json; then echo "FAILED: passed $1"; exit 1; fi; }

build filed.pdf 2-3
must_pass "a faithful copy"
ocrmypdf --skip-text --output-type pdf --optimize 0 filed.pdf filed.pdf
must_pass "a copy with an OCR layer"
[[ -n $(pdftotext filed.pdf - | tr -d '[:space:]') ]] || { echo "FAILED: OCR added no text"; exit 1; }

build filed.pdf 1,3
must_fail "the wrong page"

build filed.pdf 2-3
python3 - <<'PY'
import pikepdf
pdf = pikepdf.open("filed.pdf", allow_overwriting_input=True)
pdf.pages[1].contents_add(pdf.make_stream(b"q 1 g 0 0 300 700 re f Q"))
pdf.save("filed.pdf")
PY
must_fail "a page with part of it painted over"

build filed.pdf 2
must_fail "a missing page"

echo "scanned-mail: all tests passed"
