# Ibuprofen report editing

## Files to edit

- `ibuprofen_integrated_final_20261221.md` is the report source.
- `figures/` contains the images referenced by the Markdown report.
- `skill/` contains the writing workflow and reusable scripts.
- `report_build_integrated_final.py` recreates the integrated report and its generated figures from the included source assets and MOPAC outputs. It writes the Markdown and DOCX files at the repository root.

For ordinary text edits, edit the Markdown file directly. Keep image links relative to the repository root, for example `figures/integrated_fig1_identity.png`.

## Rebuild in another environment

Use Python 3.10 or newer, then install the Python packages:

```bash
python -m pip install -r requirements-report.txt
```

Run the integrated report generator from any working directory:

```bash
python report_build_integrated_final.py
```

The script uses the small set of files under `results/ibuprofen/` and writes updated figures into `figures/`, plus the Markdown and DOCX report at the repository root. It does not rerun synthesis models or MOPAC.

To render the edited Markdown as DOCX without regenerating the full report, use:

```bash
python skill/synthesis-report/scripts/md_to_docx.py ibuprofen_integrated_final_20261221.md ibuprofen_integrated_final_20261221.docx
```

To make a PDF, export the DOCX with Microsoft Word or LibreOffice Writer. For example, with LibreOffice installed:

```bash
libreoffice --headless --convert-to pdf ibuprofen_integrated_final_20261221.docx
```

Korean text in generated figures uses Malgun Gothic when available; install a Korean font such as Noto Sans CJK on Linux for matching glyph coverage.

## Included build inputs

`results/ibuprofen/` contains only the original input SMILES, route overview and step images used by the generator, the EPI Suite screenshot included in the report, and the MOPAC SDF/ARC/OUT files used for its molecular figures. No model checkpoints or unrelated run outputs are required to edit and rebuild this report.
