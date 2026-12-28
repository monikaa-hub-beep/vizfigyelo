#!/usr/bin/env python3
"""Reads OVF's yearly "Reggeli vízállások" Excel exports (data.vizugy.hu, file names like mi_MI_FE_VA_2026.xlsx)
and writes data/gauge_meta.json: for each gauge the river, operating water directorate, gauge zero and start of record.
Run by hand when you add such a file (needs `pip install openpyxl`); the weekly workflow only reads the JSON.
Usage: python collector/vizugy_meta.py data/mi_MI_FE_VA_2026.xlsx [more.xlsx ...]
"""
import json, sys
from pathlib import Path
import openpyxl

OUT = Path(__file__).resolve().parent.parent / "data" / "gauge_meta.json"

def main(paths):
    meta = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for p in paths:
        rows = list(openpyxl.load_workbook(p, data_only=True).worksheets[0].iter_rows(values_only=True))
        for i, r in enumerate(rows):
            if not (r[0] and str(r[0]).startswith("Felszíni állomás")): continue
            nm = [c for c in rows[i + 1] if c is not None]
            if len(nm) < 2: continue
            river, _, place = str(nm[0]).partition(", ")
            r3 = [c for c in rows[i + 2] if c is not None]; r4 = [c for c in rows[i + 3] if c is not None]; r5 = [c for c in rows[i + 4] if c is not None]
            meta[str(int(nm[1]))] = {"river": river, "place": place, "op": str(r5[-1]),
                                     "zero": r3[4] if len(r3) > 4 else None, "km": r3[-1] if len(r3) > 6 else None, "start": str(r4[-1]).rstrip(".")}
    OUT.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"wrote {OUT} ({len(meta)} gauges)")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1:])
