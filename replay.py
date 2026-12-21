"""Regenerate the "Annual Wind Power Absorption Rate (%)" column of Supplementary Table 11
("Wind Power Absorption Status") with NumPy's legacy RandomState, seed 42, and compare every
row with the published table (supplementary_table_11.csv).

Recipe: seed 42, take 120 uniform draws (stream positions 0-119, not matched to any printed
column), then 120 more (positions 120-239), one per table row in order, as
uniform(88.65, 97.65) = 88.65 + 9 * u. The printed value is that number less 0.0013, rounded
to two decimals (see README, "Not explained", for the 0.0013).

Writes compare.csv (published, generated, diff for every row) and exits non-zero unless every
claimed row (all rows except 1, 51 and 73) is reproduced at its printed precision.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
COL = 'Annual Wind Power Absorption Rate (%)'
NOT_CLAIMED = {1, 51, 73}   # rows whose printed rate is not the draw at their position
OFFSET = 0.0013             # any value from 0.00119 to 0.00155 gives the same result

rows = list(csv.DictReader(open(HERE / 'supplementary_table_11.csv', encoding='utf-8')))
assert len(rows) == 120

rs = np.random.RandomState(42)
first_draws = rs.uniform(0.0, 1.0, 120)      # stream positions 0-119
rates = rs.uniform(88.65, 97.65, 120)         # stream positions 120-239, rows 1-120

out = []
ok = n = plain = 0
for k, r in enumerate(rows):
    row = int(r['row'])
    pub_text = r[COL]
    pub = float(pub_text)
    gen = float(rates[k])
    printed = f'{gen - OFFSET:.2f}'
    claimed = row not in NOT_CLAIMED
    if claimed:
        n += 1
        ok += printed == pub_text
        plain += f'{gen:.2f}' == pub_text
    d = pub - gen
    out.append({'row': row, 'page': r['page'], 'Wind Farm': r['Wind Farm'], 'stream_position': 120 + k,
                'published': pub_text, 'generated': repr(gen),
                'diff': '0' if d == 0 else f'{d:.2e}'})

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

print('Supplementary Table 11, "Annual Wind Power Absorption Rate (%)", rows 1-120')
print('NumPy RandomState(42): draws 120-239 as uniform(88.65, 97.65), printed as round(x - 0.0013, 2)')
print(f'rows not claimed (printed value differs from the draw at that position): {sorted(NOT_CLAIMED)}')
print(f'plain round(x, 2) without the 0.0013: {plain} of {n} claimed rows')
print(f'{ok} of {n} claimed rates reproduced at the printed precision.')
sys.exit(0 if ok == n else 1)
