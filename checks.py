"""Consistency checks on Supplementary Table 11 that need no generator, plus a few that
compare the generator's values with the paper's own summaries. NumPy only.

Reads supplementary_table_11.csv, supplementary_table_12.csv, supplementary_data_2_fig2g.csv
and figure_comparison.csv (written by extract_table.py and make_overlays.py).
"""

import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
RATE = 'Annual Wind Power Absorption Rate (%)'
GEN = 'Annual Power Generation (MW·h)'
ABS = 'Annual Wind Power Absorption (MW·h)'


def load(name):
    return list(csv.DictReader(open(HERE / name, encoding='utf-8')))


t11 = load('supplementary_table_11.csv')
t12 = load('supplementary_table_12.csv')
sd2 = load('supplementary_data_2_fig2g.csv')
fig = load('figure_comparison.csv')

rate = np.array([float(r[RATE]) for r in t11])
gen = np.array([float(r[GEN]) for r in t11])
absn = np.array([float(r[ABS]) for r in t11])
draws = np.random.RandomState(42).uniform(88.65, 97.65, 240)[120:]   # rows 1-120
claimed = np.ones(120, bool)
claimed[[0, 50, 72]] = False

n_obs = 0


def obs(text):
    global n_obs
    n_obs += 1
    print(f'{n_obs}. {text}')


# 1. Supplementary Data 2 (source data of Fig. 2g) holds the same 120 rows
same = names = 0
for a, b in zip(t11, sd2):
    names += a['Wind Farm'].split() == str(b['Wind Farm Name']).split()
    same += (float(a[GEN]) == float(b['Annual Output/MW·h'])
             and float(a[ABS]) == float(b['Annual Electricity Consumption From Wind Farms/MW·h'])
             and round(float(a[RATE]) / 100, 6) == round(float(b['Annual Electricity Consumption Rate']), 6))
obs(f'Supplementary Data 2, sheet "fig.2", panel g) (sheet rows {sd2[0]["sheet_row"]}-{sd2[-1]["sheet_row"]}): '
    f'{same} of 120 rows have the same generation, absorption and rate (as a fraction, 4 decimals) '
    f'as Supplementary Table 11, in the same order ({names} with the same wind-farm name).')

# 2. Absorption = generation x printed rate
exact = 0
worst = Decimal(0)
for r in t11:
    v = Decimal(r[GEN]) * Decimal(r[RATE]) / 100
    exact += v.quantize(Decimal('0.01'), ROUND_HALF_UP) == Decimal(r[ABS])
    worst = max(worst, abs(v - Decimal(r[ABS])))
obs(f'"Annual Wind Power Absorption" = generation x printed rate / 100: {exact} of 120 rows equal it '
    f'rounded to 0.01 MW·h; all 120 within {worst:.4f} MW·h (the absorption column follows the '
    f'printed rate, including rows 1, 51 and 73).')

# 3. Plain rounding of the draws, and the 0.0013 offset
plain = np.array([f'{d:.2f}' == r[RATE] for d, r in zip(draws, t11)])
low = [int(t11[k]['row']) for k in range(120) if claimed[k] and not plain[k]]
lo = max(rate[claimed] - 0.005 - draws[claimed])
hi = min(rate[claimed] + 0.005 - draws[claimed])
obs(f'Plain round(x, 2) of the draws gives {int((plain & claimed).sum())} of 117 claimed rows. The other '
    f'{len(low)} (rows {", ".join(map(str, low))}) are printed 0.01 below round(x, 2), with draws '
    f'{min(draws[k - 1] % 0.01 for k in low):.5f} to {max(draws[k - 1] % 0.01 for k in low):.5f} above a multiple '
    f'of 0.01 (round(x, 2) rounds up from 0.005). Every shift d in [{lo:.5f}, {hi:.5f}] makes round(x + d, 2) equal all 117; '
    f'so does a scale factor in [{max((rate[claimed] - 0.005) / draws[claimed]):.7f}, '
    f'{min((rate[claimed] + 0.005) / draws[claimed]):.7f}].')

# 4. Rows that do not follow the stream
for k in (0, 50, 72):
    obs(f'Row {k + 1} ({t11[k]["Wind Farm"]}): printed {t11[k][RATE]}%, draw {120 + k} gives '
        f'{draws[k] - 0.0013:.2f}% (difference {rate[k] - round(draws[k] - 0.0013, 2):+.2f}).')

# 5. The paper's summary statements
obs(f'Range of the printed rates {rate.min():.2f}% to {rate.max():.2f}%, mean {rate.mean():.2f}% '
    f'(text: "ranges from 88.69% to 97.52%, with an average of ~93%").')
obs(f'{(rate > 95).sum()} of 120 rates ({(rate > 95).mean():.1%}) exceed 95% (text: "about 20%"); '
    f'{(rate >= 96).sum()} ({(rate >= 96).mean():.1%}) are 96% or more (Fig. 2 legend: "~16%"); '
    f'{((rate >= 90) & (rate <= 95)).sum()} lie in 90%-95% (text: "most fall within the 90%-95% range").')
obs(f'Generation ranges {gen.min() / 1000:.1f} to {gen.max() / 1000:.0f} GW·h and absorption '
    f'{absn.min() / 1000:.1f} to {absn.max() / 1000:.0f} GW·h (text: "32.7 GWh to 4613 GWh" and '
    f'"31.2 GWh to 4132 GWh").')

# 6. Fig. 2h interval counts
FIG2H = [18, 35, 20, 28, 19]   # counts printed on the published Fig. 2h, intervals 88-90 ... 96-98%
edges = [88, 90, 92, 94, 96, 98]
upper = [int(((rate > a) & (rate <= b)).sum()) for a, b in zip(edges, edges[1:])]
lower = [int(((rate >= a) & (rate < b)).sum()) for a, b in zip(edges, edges[1:])]
gen_counts = [int(((draws - 0.0013 > a) & (draws - 0.0013 <= b)).sum()) for a, b in zip(edges, edges[1:])]
obs(f'Fig. 2h prints {FIG2H} farms in 88-90, 90-92, 92-94, 94-96 and 96-98%. The printed rates give '
    f'{upper} with intervals (a, b] and {lower} with [a, b). The 120 draws themselves (rows 1, 51 and 73 '
    f'as drawn) give {gen_counts} with (a, b].')

# 7. Supplementary Table 12 from Table 11
i = 0
ok = 0
sizes = []
for r in t12:
    G = float(r['Annual Wind Power Generation (MW·h)'])
    j, s = i, 0.0
    while j < 120 and round(s) < G - 0.5:
        s += gen[j]
        j += 1
    A = absn[i:j].sum()
    sizes.append(j - i)
    ok += (round(s) == G and round(A) == float(r['Annual Wind Power Absorption (MW·h)'])
           and f'{A / s * 100:.2f}' == r['Wind Power Absorption Rate After Optimization (%)']
           and f'{A / s * 100 - 85:.2f}' == r['Increase in Wind Power Absorption Rate (%)']
           and round(A - 0.85 * s) == float(r['Wind Power Absorption Increase (MW·h)']))
    i = j
obs(f'Supplementary Table 12: splitting Table 11 into consecutive runs of {sizes} farms (total {sum(sizes)}), '
    f'{ok} of 23 aggregate rows equal the sums of generation and absorption, their ratio, the ratio minus '
    f'85%, and absorption minus 85% of generation, to the printed digits.')

# 8. Fig. 2g
dg = np.array([float(r['generation_diff_GWh']) for r in fig])
da = np.array([float(r['absorption_diff_GWh']) for r in fig])
agree = (np.abs(dg) <= 12) & (np.abs(da) <= 12)
bad = [r['row'] for r, a in zip(fig, agree) if not a]
r1 = fig[0]
obs(f'Fig. 2g: {agree.sum()} of 120 bars equal Table 11 within ±12 GW·h in both generation and absorption '
    f'(median |difference| {np.median(np.abs(dg)):.1f} and {np.median(np.abs(da)):.1f} GW·h; one image pixel '
    f'is 5.6 GW·h); not within it: row(s) {", ".join(bad)}. Row 1: absorption measured {r1["absorption_plotted_GWh"]} '
    f'GW·h, table {float(r1["absorption_table_GWh"]):.1f} (printed 90.92%); the drawn 95.92% would give '
    f'{gen[0] * (draws[0] - 0.0013) / 1e5:.1f}.')

# 9. Draws 0-119 against the generation column
first = np.random.RandomState(42).random_sample(120)
r_lin = np.corrcoef(first, gen)[0, 1]
r_best = max(abs(np.corrcoef(np.random.RandomState(42).random_sample(400)[o:o + 120], gen)[0, 1])
             for o in range(0, 281))
obs(f'Draws 0-119 (the 120 before the rate block) against "Annual Power Generation": correlation '
    f'{r_lin:+.3f}; the largest |correlation| of the generation column with any 120 consecutive draws '
    f'0-399 is {r_best:.3f}, so generation is not an affine map of this stream.')
