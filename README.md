# BIOS 5204 — Spring 2027

Draft course website and institutional-style syllabus. Edit `syllabus.qmd` as the primary syllabus source. The first course-information pipe table is used to populate the Word cover; preserve its field labels. Schedule and project pages are separate summaries and must be synchronized if the syllabus changes.

## Preview website

Install Quarto, then run `quarto preview` or `quarto render --to html` from this directory. GitHub Pages deployment workflow is retained from the original project. Do not publish until policies and dates are approved.

## Build institutional-style Word syllabus

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/build_syllabus.py
```

The script uses Pandoc (standalone or bundled with Quarto) and python-docx. It generates `output/BIOS5204_Syllabus_2027.docx`. Open in Word and export as PDF, or use LibreOffice headless: `soffice --headless --convert-to pdf --outdir output output/BIOS5204_Syllabus_2027.docx`. Regenerate PDF after changes. The supplied PDF and Word are review drafts.

The original school DOTX is archived in `templates/`. The logo is extracted from that template; the Word layout is reconstructed in code using its navy palette, headings, contact table and page numbering. Direct use of the DOTX as Pandoc reference produced broken tables, so the build uses Pandoc's default reference and explicit styling instead. This is not a pixel-identical reproduction or an approved institutional document.

## Review before release

Confirm academic calendar, course title/CRN, contact details, attendance and AI policies, grading scale, textbook, NHANES cycle, accommodation language and support contacts. Lecture and homework pages are scaffolds. Keep solutions and student information off the public site. Do not distribute the original institutional template publicly without permission.

## Automatic builds (Version 3)

On macOS install Quarto and LibreOffice (official installers or `brew install --cask quarto libreoffice`). Install Python 3 and macOS command line tools if `make` is unavailable. From the project root:

```sh
make setup
make all
make watch
```

`make watch` builds once on startup, then rebuilds Word, PDF and the HTML website after source changes settle for one second. Keep this Terminal running; Ctrl+C stops it. Generated files are not watched, preventing rebuild loops. Changes during a build are picked up on the next scan. If a build fails, fix the source and save again. Do not run multiple builders concurrently. Use `make documents` to generate only Word/PDF. The Mac LibreOffice application path is detected automatically; override with `SOFFICE=/path/to/soffice` or `QUARTO=/path/to/quarto` if needed. Word and PDF are staged before replacement; a failed website render may leave the website older than the documents. Website output is in `docs/`; document output is in `output/`. To view the site after a build, open `docs/index.html` or use a local server (`python3 -m http.server 8000 --directory docs`). Avoid concurrent `quarto preview` renders while watching.

The manual GitHub Pages workflow now regenerates the documents before rendering the site. It does not publish automatically on save. Keep the repository private until approved. Course schedule and project summaries still require separate edits when their content changes. The output filenames remain fixed for Spring 2027. Quarto rendering and GitHub deployment require testing on the target environment.

## R-only curriculum revision (streamlined)

Modules 1–12 cover core skills; Modules 13–15 focus on the applied project. Optional enrichment is not assessed. RStudio is supported, Quarto is optional, and debugging is practiced throughout. Homework is scheduled in modules 2, 3, 4, 6, 7, 8, 10 and 12. Project milestones are in modules 5, 9 and 13; final submission in module 15. Introduce the project in module 3 and provide the survey template by module 12. ID529 is a reference; no teaching materials were copied. Confirm dates, R-only approval and NHANES cycle before release. Run `make all` to regenerate the website. This source archive excludes Git metadata, local environments and stale generated HTML.
