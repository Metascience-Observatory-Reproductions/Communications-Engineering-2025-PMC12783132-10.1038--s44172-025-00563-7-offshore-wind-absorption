"""Transcribe Supplementary Table 11 ("Wind Power Absorption Status", pages 32-33 of the
Supplementary Information PDF) into supplementary_table_11.csv.

Reads sources/44172_2025_563_MOESM1_ESM.pdf (the journal's Supplementary Information file,
not committed) with PyMuPDF. Each row is a wind-farm name (one or two printed lines) followed
by three numbers: annual power generation, annual absorption and the absorption rate.
The printed text of every cell is kept as it appears.
"""

import csv
import re
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / '44172_2025_563_MOESM1_ESM.pdf'

doc = fitz.open(PDF)
lines = []
for page_no in (32, 33):
    for line in doc[page_no - 1].get_text().splitlines():
        lines.append((page_no, line.strip()))

# the table runs from its title to the line number 778 that follows it
start = next(i for i, (_, s) in enumerate(lines) if s.startswith('Supplementary Table 11'))
end = next(i for i, (_, s) in enumerate(lines) if i > start and s == '778')
body = lines[start + 1:end]
# skip the header (up to and including the last header line)
hdr_end = next(i for i, (_, s) in enumerate(body) if s == 'Absorption Rate (%)')
body = [(p, s) for p, s in body[hdr_end + 1:] if s]

number = re.compile(r'^\d+(\.\d+)?%?$')
rows, name = [], []
i = 0
while i < len(body):
    page, s = body[i]
    if number.match(s):
        gen, absn, rate = body[i][1], body[i + 1][1], body[i + 2][1]
        assert rate.endswith('%') and not gen.endswith('%') and not absn.endswith('%'), (gen, absn, rate)
        rows.append({'row': len(rows) + 1, 'page': page, 'Wind Farm': ' '.join(name),
                     'Annual Power Generation (MW·h)': gen,
                     'Annual Wind Power Absorption (MW·h)': absn,
                     'Annual Wind Power Absorption Rate (%)': rate[:-1]})
        name = []
        i += 3
    else:
        name.append(s)
        i += 1

with open(HERE / 'supplementary_table_11.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(rows[0]))
    w.writeheader()
    w.writerows(rows)
print(f'{len(rows)} rows written to supplementary_table_11.csv')

# ---- Supplementary Table 12 ("Wind Power Absorption Rate After Optimization", pages 33-34) ----
lines = []
for page_no in (33, 34):
    lines += [s.strip() for s in doc[page_no - 1].get_text().splitlines() if s.strip()]
start = next(i for i, s in enumerate(lines) if s.startswith('Supplementary Table 12'))
t = lines[start:]
i = next(k for k, s in enumerate(t) if s == '(MW·h)' and k > 5 and t[k + 1] == '1') + 1
cols = ['Aggregated System', 'Annual Wind Power Generation (MW·h)', 'Annual Wind Power Absorption (MW·h)',
        'Wind Power Absorption Rate After Optimization (%)', 'Increase in Wind Power Absorption Rate (%)',
        'Wind Power Absorption Increase (MW·h)']
t12 = []
while len(t12) < 23:
    if not t[i].isdigit():          # page furniture between the two pages
        i += 1
        continue
    v = t[i:i + 6]
    t12.append(dict(zip(cols, [v[0], v[1], v[2], v[3].rstrip('%'), v[4].rstrip('%'), v[5]])))
    i += 6
with open(HERE / 'supplementary_table_12.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, cols)
    w.writeheader()
    w.writerows(t12)
print(f'{len(t12)} rows written to supplementary_table_12.csv')

# ---- Supplementary Data 2 (44172_2025_563_MOESM4_ESM.xlsx), panel g) of sheet "fig.2" ----
import openpyxl  # noqa: E402

ws = openpyxl.load_workbook(HERE / 'sources' / '44172_2025_563_MOESM4_ESM.xlsx', data_only=True).worksheets[0]
cells = list(ws.iter_rows(min_row=1, max_row=ws.max_row))
g_at = next(r[0].row for r in cells if r[0].value == 'g)')
header = [c.value for c in cells[g_at][:5]]          # the row after "g)"
sd2 = []
for r in cells[g_at + 1:g_at + 121]:
    sd2.append({'sheet_row': r[0].row, **{h: repr(c.value) if isinstance(c.value, float) else c.value
                                          for h, c in zip(header, r[:5])}})
with open(HERE / 'supplementary_data_2_fig2g.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(sd2[0]))
    w.writeheader()
    w.writerows(sd2)
print(f'{len(sd2)} rows written to supplementary_data_2_fig2g.csv (sheet rows {sd2[0]["sheet_row"]}-{sd2[-1]["sheet_row"]})')
