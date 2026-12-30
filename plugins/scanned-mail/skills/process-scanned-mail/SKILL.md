---
name: process-scanned-mail
description: Use when the user asks to process scans, scanned mail, new scans or the mail pile. Splits each scanner PDF into its documents, files them into the user's records tree by the tree's own naming rules, verifies the copies, logs the run, clears the scans folder and routes action items.
---

# Process scanned mail

Paper mail is scanned in batches into one **scans folder**: one PDF per
scanner run, several documents per PDF, with a noisy OCR text layer. This
skill turns a batch into filed, verified, named records and empties the scans
folder. Nothing is filed until the user approves a manifest, and nothing is
deleted until a verifier passes.

Two files in the scans folder are never scans:

- `_Mail Processing Log.md`: append-only run log.
- `_Mail Profile.md` (optional): the user's own folder routes, naming
  patterns, recurring-mail rules and where action items go. Read it first if
  it exists. [profile.example.md](profile.example.md) shows its shape.

## 0. Find the folders

**Scans folder.** Use the first of these that gives an answer:

1. A path in the invocation arguments.
2. A path recorded in memory, the project's agent instructions (`AGENTS.md`,
   `CLAUDE.md`), or the profile.
3. A search of the folders you can reach (connected folders, `~/Documents`,
   `~/Desktop`, sync folders such as Seafile, Dropbox, iCloud Drive,
   OneDrive, and mounted volumes), at most four levels deep, for a folder
   that holds `_Mail Processing Log.md`, or a folder named `scans` that holds
   scanner-named PDFs (`img*.pdf`, `scan*.pdf`, `YYYYMMDD*.pdf`).

One clear candidate: say which one you use and why, and go on. Several, none,
or a candidate that disagrees with a recorded path (the folder moved): ask
the user, listing what you found. Record the answer where the next run will
find it (memory, or the profile).

**Records root.** Default to the scans folder's parent. Check that it looks
like a records tree (top-level folders such as Financial, Medical, Legal,
School). If it does not, ask.

**Where to run.** Work where the folder is. In a local session, use the
shell. In a remote session that reaches the user's computer through device
tools, run commands there (in Claude, `device_bash`, folder under
`$HOME/mnt/<name>`) and copy files to your own machine only to look at page
images. Keep helper
files in a scratch folder outside the records tree, and remove that folder
when the run ends. Needed: `pdfinfo`,
`pdftotext`, `pdftoppm`, `qpdf`, Python 3 with `pikepdf` and Pillow;
`ocrmypdf` for scans saved without OCR. All are in apt; Homebrew has all but
`pikepdf`, which comes from pip.

## 1. Inventory

- List the scan PDFs in scan-time order (filename timestamp, else mtime).
  Ignore `._*` AppleDouble sidecars and the two files above.
- `pdfinfo` each for page count; `pdftotext -layout` per page for a first
  read.
- Render `pdftoppm -r 60 -png`, tile into contact sheets with Pillow, and
  **look at every page**. OCR alone is too noisy to segment. Zoom in
  (150 dpi crop) on anything you name or act on: account endings, dates,
  amounts, names.

## 2. Segment into documents

Boundaries come from a change of letterhead or sender, a new salutation, a
new account number, a new date, "page X of Y", and a change of addressee.
Check across PDF boundaries: the last document of one scan may continue into
the next. Mark:

- **Blank backs**: drop.
- **Rotated pages** (landscape tables scanned sideways, backs upside down):
  fix with a `/Rotate` delta (+90 clockwise, +180). Check visually afterwards.
- **Duplicates** of something already filed (same date and subject at the
  destination): ask before filing a second copy.

## 3. Classify

- **Keep**: anything with account, legal, tax, medical, insurance, vehicle,
  ID, school or voting significance; letters that change terms; benefit
  statements (EOBs); certificates and titles.
- **Keep + Action**: Keep, and it asks for something or sets a deadline.
- **Discard**: marketing, solicitations, card offers, catalogs, inserts,
  envelopes, generic privacy notices, copies of what the user already gets
  electronically. Discards are still listed in the log.
- **Physical originals** (titles, certificates, checks, cards): file the
  scan, and add an action to store the paper original safely.

A first-of-its-kind judgment call goes to the user with a proposed rule.
Record the answer in the profile.

## 4. Name and route

Name files `YYYY-MM-DD - Description.pdf`, using the **document's own date**
(the letter date), not the scan date. Before naming, `ls` the destination and
match the style of its siblings. The profile's routes and patterns win over
anything below. Without a profile, use common shapes such as
`Financial/Accounts/<Institution>/`, `Financial/Taxes/<tax year>/`,
`Financial/Bills/<kind>/`, `Medical/<person>/` (prefix files with the
person's first name), `Legal/`, `School/<person>/`, `Voting/<year>/`, and
create no new top-level folder without asking.

## 5. Manifest, then approval

Show one table: `# | Source → pages | Document (key facts) | Destination |
Verdict`, then the dropped pages, the documents that will get OCR (step 7a),
and the action items. Ask the user to
approve before writing anything, even when past runs were approved as
proposed. In the same message, say that approving also deletes the scans once
verification passes, discarded and blank pages included, for good.

## 6. Build

Write the plan as JSON in the scratch folder (format in the header of
`scripts/verify.py`, beside this file), listing every page you do not file
under `dropped`. Then build each document with `qpdf` in the scratch folder,
make it searchable there with `ocrmypdf`, and move it into place with `mv -n`,
which never overwrites:

```bash
qpdf --empty --compress-streams=n --decode-level=none \
  --pages "$A" 1-2 "$B" 3 -- --rotate=+90:2 "$scratch/01.pdf"
ocrmypdf --skip-text --output-type pdf --optimize 0 "$scratch/01.pdf" "$scratch/01.pdf"
mv -n "$scratch/01.pdf" "<destination>"
```

`--pages` takes source files and page numbers in the order they are filed.
`--rotate=+90:2` turns page 2 of the new file 90 degrees clockwise; repeat it
for each rotated page. The two flags before `--pages` keep the scan's own
streams, so nothing is re-encoded. Never give `qpdf` a destination inside the
records tree: it overwrites. Create a destination folder only if the user
approved it. A file left in the scratch folder means its destination already
exists: stop and ask.

Every filed document must end up searchable. `ocrmypdf` adds invisible text to
the pages that have none and leaves the images as they were; `-l` sets the
language. Keep those flags: without them it may re-encode the scan, and add
none that clean, deskew or rotate. Skip it only if the profile says OCR is
off. Never OCR the scans themselves. Some scanner settings save PDFs (often
PDF/A) without OCR; if every batch arrives without text, mention the
scanner's searchable-PDF option once.

## 7. Verify (required before deleting)

```bash
python3 -I <skill dir>/scripts/verify.py plan.json
```

It checks that every scan page is filed or listed as dropped, page count,
size and rotation, that every image is byte for byte the scan's, that every
page renders like its source page, and that text the scan had is unchanged.
Then look at every filed file that has a rotated page to confirm it reads
upright. Go on only on `ALL OK`. On a `FAIL`, keep the scans and tell the
user.

## 8. Log

Append a `## YYYY-MM-DD, run N` section to `_Mail Processing Log.md`: the
sources (file, page count, scan time), the manifest with final paths, dropped
pages, discarded documents, the verification line and the actions raised.
Create the file with a one-paragraph header if it is missing. The log holds
paths and short descriptions only, never full account numbers.

## 9. Delete the scans

Delete the processed PDFs and their `._` sidecars, never the log or the
profile. If deleting needs a permission (a remote device's delete grant, for
example), ask for it once, for the records root. If it is refused, move the
scans to `<scans folder>/_processed/` and say so. If the scanner also leaves
copies elsewhere (some save to `~/Documents` too), mention them and do not
delete them without asking.

## 10. Route action items

Send each action where the profile says (calendar, task list, notes), or ask
the first time and record the answer. Good defaults:

- **Deadlines**: one all-day calendar event per deadline, dated a couple of
  weeks before the real deadline, titled with the sender and the ask, with
  the letter's details, contact and filed path in the description.
- **Context**: a dated note in the user's notes system: what came in, why it
  matters, the deadlines, where each file went.
- Informational items and things the user will do today get no event.

## Recurring mail

Keep rules for mail that comes again (benefit statements, account-term
notices, title packets) in the profile's "Recurring mail" section, and follow
them.

## Finish

Report: files written (count and folders), what was discarded, the
verification result, scans deleted, where actions went, and anything left for
the user (paper originals, stray copies, decisions).
