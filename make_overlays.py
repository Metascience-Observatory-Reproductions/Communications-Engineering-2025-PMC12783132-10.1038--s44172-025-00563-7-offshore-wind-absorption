"""Compare Supplementary Table 11 with Fig. 2g of the article (horizontal stacked bars, one
per wind farm: "Annual electricity consumption" and "Unconsumption", x axis "Wind power
Consumption (GW·h)", y axis "Number" 1-120).

Reads sources/PMC12783132.1.pdf (the article PDF from the PMC Open Access bucket; not
committed), supplementary_table_11.csv and compare.csv. Fig. 2 panels c-l are one raster image
on page 4 of the PDF; the axis tick labels of panel g are PDF text. The calibration uses only
those tick labels: the centres of the "0" and "5000" labels on the x axis and of the "20" and
"120" labels on the y axis.

For every bar it reads, along the pixel row at the bar's centre, where the bar ends (generation)
and where the light-red "Unconsumption" part starts (absorption), and writes
figure_comparison.csv.

The article is licensed CC BY-NC-ND 4.0, so no image containing the published figure is
committed. This script writes:
  overlays/figure_2g_replot.png   the table's values drawn as bars, with the bar ends measured
                                  from the published panel as markers (no published pixels);
  sources/overlays_local/figure_2g_overlay.png   the published panel with the table's values
                                  drawn on top (kept locally, not committed).
"""

import csv
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib
import numpy as np

matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / 'sources' / 'PMC12783132.1.pdf'
PAGE = 4
TOL = 12.0   # GW·h, about two image pixels (one pixel = 5.6 GW·h)

doc = fitz.open(PDF)
page = doc[PAGE - 1]

# ---- the raster that holds panels c-l, and where it sits on the page -------------------
xref = max(page.get_images(), key=lambda im: im[2] * im[3] if page.get_image_rects(im[0])
           and page.get_image_rects(im[0])[0].y0 > 300 else 0)[0]
rect = page.get_image_rects(xref)[0]
pix = fitz.Pixmap(doc, xref)
img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
sx = rect.width / pix.width     # points per image pixel
sy = rect.height / pix.height


def label_centre(text, x_lo, x_hi, y_lo, y_hi):
    """Centre (x, y) in points of the tick label `text` inside the given page box."""
    for w in page.get_text('words'):
        if w[4] == text and x_lo < w[0] < x_hi and y_lo < w[1] < y_hi:
            return (w[0] + w[2]) / 2, (w[1] + w[3]) / 2
    raise ValueError(text)


# x axis of panel g: labels 0 ... 5000 under the panel (page y about 443 pt)
x_0 = label_centre('0', 295, 310, 440, 446)[0]
x_5000 = label_centre('5000', 500, 530, 440, 446)[0]
# y axis of panel g: labels 20 ... 120 left of the panel (page x about 292-301 pt)
y_20 = label_centre('20', 290, 300, 410, 425)[1]
y_120 = label_centre('120', 288, 300, 305, 320)[1]


def gwh_to_px(v):
    return (x_0 + v * (x_5000 - x_0) / 5000 - rect.x0) / sx


def px_to_gwh(p):
    return (p * sx + rect.x0 - x_0) * 5000 / (x_5000 - x_0)


def number_to_py(n):
    return (y_20 + (n - 20) * (y_120 - y_20) / 100 - rect.y0) / sy


# ---- the table's values -----------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / 'supplementary_table_11.csv', encoding='utf-8')))
gen = np.array([float(r['Annual Power Generation (MW·h)']) for r in rows]) / 1000
absn = np.array([float(r['Annual Wind Power Absorption (MW·h)']) for r in rows]) / 1000
cmp_rows = list(csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8')))
reproduced = []
for c in cmp_rows:
    pub, g = c['published'], float(c['generated'])
    reproduced.append(f'{g - 0.0013:.2f}' == pub and int(c['row']) not in (1, 51, 73))
reproduced = np.array(reproduced)

# ---- measure each bar --------------------------------------------------------------------
x_start = int(round(gwh_to_px(0))) + 2


def bar_ends(y):
    """Generation end and absorption end (GW·h) along image row y, or None.

    Bar pixels are tinted (light cyan or light red); white and grey (axis lines) are not.
    The bar is the tinted run that starts at the y axis, allowing gaps of up to 2 pixels
    (the thin light edge between the two parts of a bar)."""
    seg = img[y, x_start:]
    tinted = (seg.min(axis=1) < 240) & (seg.max(axis=1) - seg.min(axis=1) > 8)
    pink = (seg[:, 0] > 200) & (seg[:, 0] - seg[:, 1] > 40)
    if not tinted[:3].any():
        return None
    end, gap = 0, 0
    for i in range(len(seg)):
        if tinted[i]:
            end, gap = i + 1, 0
        else:
            gap += 1
            if gap > 2:
                break
    p = np.where(pink[:end])[0]
    a_end = p[0] if len(p) else end
    return px_to_gwh(x_start + end), px_to_gwh(x_start + a_end)


# one image row per bar: the row nearest the bar's centre from the y-axis calibration
measured = [bar_ends(int(round(number_to_py(k + 1)))) for k in range(120)]

out = []
for k, r in enumerate(rows):
    g_m, a_m = measured[k] if measured[k] else (float("nan"), float("nan"))
    out.append({'row': r['row'], 'Wind Farm': r['Wind Farm'],
                'generation_table_GWh': f'{gen[k]:.3f}', 'generation_plotted_GWh': f'{g_m:.1f}',
                'generation_diff_GWh': f'{g_m - gen[k]:.1f}',
                'absorption_table_GWh': f'{absn[k]:.3f}', 'absorption_plotted_GWh': f'{a_m:.1f}',
                'absorption_diff_GWh': f'{a_m - absn[k]:.1f}',
                'rate_reproduced_by_generator': int(reproduced[k])})
with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

dg = np.array([float(o['generation_diff_GWh']) for o in out])
da = np.array([float(o['absorption_diff_GWh']) for o in out])
both = (np.abs(dg) <= TOL) & (np.abs(da) <= TOL)
print(f'Fig. 2g: {both.sum()} of 120 bars agree with Supplementary Table 11 in both generation and '
      f'absorption (±{TOL:g} GW·h); largest |difference| {np.abs(dg).max():.1f} GW·h (generation), '
      f'{np.abs(da).max():.1f} GW·h (absorption)')
print(f'  rows whose rate the generator reproduces: {(both & reproduced).sum()} of {reproduced.sum()} agree; '
      f'other rows: {(both & ~reproduced).sum()} of {(~reproduced).sum()} agree')

# ---- committed replot: table values as bars, measured bar ends as markers ---------------
title = (f'Fig. 2g replotted from Supplementary Table 11: {both.sum()} of 120 plotted bars '
         f'equal the table (±{TOL:g} GW·h)')
fig, ax = plt.subplots(figsize=(9, 11))
n = np.arange(1, 121)
ax.barh(n, absn, height=0.8, color='#cdeef0', label='Table 11: annual absorption')
ax.barh(n, gen - absn, left=absn, height=0.8, color='#f0a0a0', label='Table 11: generation − absorption')
for k in range(120):
    col = 'red' if reproduced[k] else 'blue'
    ax.plot([measured[k][0]] * 2, [n[k] - 0.45, n[k] + 0.45], color='black', lw=0.8)
    ax.plot([measured[k][1]] * 2, [n[k] - 0.45, n[k] + 0.45], color=col, lw=0.8)
ax.plot([], [], color='black', lw=0.8, label='bar end measured on the published Fig. 2g')
ax.plot([], [], color='red', lw=0.8, label='absorption end measured; rate reproduced by the generator')
ax.plot([], [], color='blue', lw=0.8, label='absorption end measured; rate not reproduced (rows 1, 51, 73)')
ax.set_xlim(0, 5000)
ax.set_ylim(0, 121)
ax.set_xlabel('Wind power Consumption (GW·h)')
ax.set_ylabel('Number (row of Supplementary Table 11)')
ax.set_title(title, fontsize=10)
ax.legend(loc='upper right', fontsize=8)
(HERE / 'overlays').mkdir(exist_ok=True)
fig.tight_layout()
fig.savefig(HERE / 'overlays' / 'figure_2g_replot.png', dpi=110)
plt.close(fig)

# ---- local overlay on the published panel (not committed: CC BY-NC-ND) ------------------
local = HERE / 'sources' / 'overlays_local'
local.mkdir(parents=True, exist_ok=True)
x_lo, x_hi = int(gwh_to_px(0)) - 60, pix.width
y_lo, y_hi = int(number_to_py(122)) - 10, int(number_to_py(0)) + 40
crop = img[y_lo:y_hi, x_lo:x_hi].astype(np.uint8)
fig, axs = plt.subplots(1, 2, figsize=(16, 7.5))
for a in axs:
    a.imshow(crop, extent=(x_lo, x_hi, y_hi, y_lo))
    a.set_xticks([])
    a.set_yticks([])
axs[0].set_title('Fig. 2g as published')
for k in range(120):
    yy = number_to_py(k + 1)
    axs[1].plot([gwh_to_px(gen[k])] * 2, [yy - 1.6, yy + 1.6], color='black', lw=0.7)
    axs[1].plot([gwh_to_px(absn[k])] * 2, [yy - 1.6, yy + 1.6], color='red' if reproduced[k] else 'blue', lw=0.7)
axs[1].set_title(title, fontsize=9)
fig.tight_layout()
fig.savefig(local / 'figure_2g_overlay.png', dpi=110)
plt.close(fig)
