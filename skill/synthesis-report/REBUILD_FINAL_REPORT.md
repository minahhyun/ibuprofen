# Final integrated DOCX rebuild

From the repository root, run:

```powershell
python skill/synthesis-report/scripts/rebuild_final_integrated_report.py
```

The builder uses the included report template and project-relative assets. It writes `ibuprofen_integrated_final_20261221.docx`, refreshes `figures/final_fig3_conditions_readable.png`, and inserts the deprotonated CPK panel from `figures/deprotonated_cpk.png`. It also updates section 4 with the preserved OpenCode/Codex harness comparison and its execution limitations. It does not generate a PDF.
