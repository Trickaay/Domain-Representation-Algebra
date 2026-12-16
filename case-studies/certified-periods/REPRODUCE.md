# Reproduce the certificate-bounds figure

This regenerates the **figure** from the transcribed source table. It does **not** rerun any
certificate verifier or recompute the scientific results — those live in the source reports [S4],
which are not redistributed here.

## Requirements

- Python 3.10 or newer, from this directory
- Matplotlib (the only non-stdlib dependency)

```powershell
python -m pip install matplotlib
python scripts/render_period_bounds.py
```

Output: `figures/certified-period-radii.svg` and `.png`, plus the line
`Rendered 8 source-table observations; no numerical experiment rerun.`

## Figure check

The release check rendered all eight points separately with Matplotlib 3.11.2.
The SVG labels, annotated endpoints and 1728 × 896 raster dimensions agreed.
The PNG pixels differed, so the original figures are retained. The data file
is the comparison reference. Certificate verification is a different calculation.
