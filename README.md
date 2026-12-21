# Reproducing data in "Transforming offshore wind farms into synergistic aggregators to enhance renewable integration and grid flexibility—an Eastern China example" with a random number generator

**Summary**

- 117 of the 120 per-farm "Annual Wind Power Absorption Rate (%)" values in Supplementary Table 11 (Supplementary Information, pages 32–33) equal NumPy's legacy generator seeded with 42: draws 120–239, in table order, as `uniform(88.65, 97.65)`, printed with two decimals.
- 106 of the 117 equal plain rounding. The other 11 are printed 0.01 lower; subtracting 0.0013 before rounding makes all 117 equal. Rows 1, 51 and 73 are printed 5.00, 1.00 and 1.99 points below their draw.
- The paper presents these rates as results of its wind–thermal–storage aggregator model, built on "real-time wind speed data of 120 offshore wind farms". Its only random-number statement is about the thermal power regulation demand input.
- The absorption column (MW·h) equals generation × printed rate. Supplementary Table 12, the Supplementary Data 2 source data and Fig. 2g, h all follow these rates, as do the headline figures "about 20%" above 95% and "~16%" at 96% or more.

## Paper

Da Xie, Zhou Tian, Chenghong Gu, Shuangqi Li, Alexis Pengfei Zhao, Yuchuan Wang, Yanjia Wang, Ji Li, Jinyue Yan, Fredrik Gröndahl, Shunfu Lin, Xitian Wang, Yanchi Zhang, Yu Zhang, Xiangjun Li. "Transforming offshore wind farms into synergistic aggregators to enhance renewable integration and grid flexibility—an Eastern China example". *Communications Engineering* 5, 8 (2025). DOI: [10.1038/s44172-025-00563-7](https://doi.org/10.1038/s44172-025-00563-7). Europe PMC: [PMC12783132](https://europepmc.org/article/PMC/PMC12783132).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the Supplementary Information file `44172_2025_563_MOESM1_ESM.pdf`. It is linked from the article page at [doi.org/10.1038/s44172-025-00563-7](https://doi.org/10.1038/s44172-025-00563-7) and is also at <https://pmc-oa-opendata.s3.amazonaws.com/PMC12783132.1/44172_2025_563_MOESM1_ESM.pdf>. Go to Supplementary Table 11, "Wind Power Absorption Status", on pages 32–33 (line 776). Its last column, "Annual Wind Power Absorption Rate (%)", has 120 rows, one per wind farm. `supplementary_table_11.csv` in this repository is a transcription of the whole table (all four columns, 120 rows, the printed text of each cell), so you can check it against the PDF.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Communications-Engineering-2025-PMC12783132-10.1038--s44172-025-00563-7-offshore-wind-absorption.git
   cd Communications-Engineering-2025-PMC12783132-10.1038--s44172-025-00563-7-offshore-wind-absorption
   ```
3. **Install.** You need Python 3. Then run:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions. The same stream is MATLAB's `rng(42); rand`. `replay.m` runs it in GNU Octave or MATLAB.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   Supplementary Table 11, "Annual Wind Power Absorption Rate (%)", rows 1-120
   NumPy RandomState(42): draws 120-239 as uniform(88.65, 97.65), printed as round(x - 0.0013, 2)
   rows not claimed (printed value differs from the draw at that position): [1, 51, 73]
   plain round(x, 2) without the 0.0013: 106 of 117 claimed rows
   117 of 117 claimed rates reproduced at the printed precision.
   ```
   Success looks like this: the last line reads `117 of 117 ...` and the exit status is 0. The script also writes `compare.csv`, with the published value, the generated value and their difference for all 120 rows.
5. **Check it by hand, without this repository's code.** Paste this into a Python session that has NumPy:
   ```python
   import numpy as np
   rs = np.random.RandomState(42)
   rs.random_sample(120)                      # draws 0-119
   x = rs.uniform(88.65, 97.65, 6)            # draws 120-125 = table rows 1-6
   print([f'{v:.4f}' for v in x])
   print([f'{v - 0.0013:.2f}' for v in x])
   ```
   It prints:
   ```
   ['95.9170', '96.7148', '91.5120', '89.6405', '90.7014', '92.4940']
   ['95.92', '96.71', '91.51', '89.64', '90.70', '92.49']
   ```
   The last five equal Supplementary Table 11, rows 2–6: Xiapu Area C 96.71%, Xiapu Area D 91.51%, Lianjiang 700,000 kW 89.64%, Xiapu Area B 90.70%, Matsu Island 92.49%. The first (95.92) is row 1, Xiapu Area A, which is printed as 90.92% (see "Not explained").
6. **The other language.** Run `octave --no-gui replay.m` (or `replay` in MATLAB). Its last line is `117 of 117 claimed rates reproduced in MATLAB/Octave.`

## Table

Supplementary Table 11, "Wind Power Absorption Status", lists 120 offshore wind farms with "Annual Power Generation (MW·h)", "Annual Wind Power Absorption (MW·h)" and "Annual Wind Power Absorption Rate (%)". It follows this sentence in the Supplementary Information (line 759): "According to the method described in Supplementary Note 4, the combined wind-fire-storage system was simulated, and the following results were obtained:". The same 120 rows, with the rate as a fraction, are panel g) of Supplementary Data 2 (`44172_2025_563_MOESM4_ESM.xlsx`, sheet `fig.2`, rows 205–324). The file description calls it "Data supporting Figure 2 (excluding panel e)".

What the paper says the values are:

- Methods: "We gather data from multiple sources: (i) the geographical distribution and real-time wind speed data of 120 offshore wind farms in the eastern coastal regions of China".
- Results ("Aggregated effects in East China"): "Figure 2f illustrates the geographic distribution of the 23 aggregators, while Fig. 2g, h present wind power absorption data for the 120 wind farms within these aggregators." and "The overall annual wind power absorption rate ranges from 88.69% to 97.52%, with an average of ~93%. Notably, about 20% of wind farms achieve an absorption rate exceeding 95%, while most fall within the 90%–95% range. These results demonstrate the effectiveness of aggregators in enhancing wind power utilization by facilitating coordinated optimization and control."
- Abstract: "Our results show that these clusters significantly enhance energy storage utilization, increase offshore wind absorption such that approximately 20% of wind farms achieve an annual generation absorption rate exceeding 95%".
- Fig. 2 legend: "h Distribution of annual generation absorption rate of wind farms, different colors represent different distribution intervals, ~16% of wind farms have an absorption rate of 96% or more."
- Supplementary Information (lines 742–747): "For wind power data, this study first conducted a detailed time series analysis of hourly recorded wind speed data throughout 2021." and "Based on an 85% annual absorption rate, we further refined the load demand curves for each wind farm to match the planned load targets."
- The only mention of random numbers is in the Supplementary Information (lines 748–750): "Simulated thermal power frequency regulation demand: The thermal power regulation demand is modeled using a Monte Carlo simulation-based random number generation technique, considering the maximum regulation capacity with a constraint of 3% of total installed capacity and hourly demand fluctuation levels between 10% and 30%." This is about the thermal plants' regulation demand, not the wind farms' absorption rates.
- Data availability: "The data that support the findings of this study are available within the paper and its Supplementary Data files." Code availability: "The code that supports the findings of this study is available from the corresponding author upon reasonable request."

## Finding

```python
import numpy as np

rs = np.random.RandomState(42)

# Stream positions 0-119: 120 uniform draws. No printed column was found to use them.
first_draws = rs.uniform(0.0, 1.0, 120)

# Stream positions 120-239: one annual absorption rate (%) per wind farm,
# in the row order of Supplementary Table 11 (rows 1-120).
rates = rs.uniform(88.65, 97.65, 120)

# Printed with two decimals, 0.0013 lower than the draw (see "Not explained").
printed = []
for x in rates:
    printed.append(round(x - 0.0013, 2))

for row in range(1, 121):
    print(row, f'{printed[row - 1]:.2f}')
```

- **Distribution.** The rates are uniform on [88.65, 97.65): `88.65 + 9 × u`, with `u` NumPy's `random_sample`. They are printed with two decimals.
- **Stream positions.** Row *k* of Supplementary Table 11 is draw 119 + *k*, for all 120 rows in the printed order, from Fujian (rows 1–23) through Jiangsu, Shanghai and Zhejiang (rows 101–120). The kit's three blocks (draws 121–169, 177–191 and 193–239) are parts of this one run. The screen did not report draws 120, 170–176 and 192. Draws 171–176 reproduce too, while 120, 170 and 192 are rows 1, 51 and 73.
- **Derived columns.** "Annual Wind Power Absorption (MW·h)" equals "Annual Power Generation" × the **printed** rate / 100: exactly, to 0.01 MW·h, in 98 rows, and within 0.0091 MW·h in all 120. It therefore follows the printed value in rows 1, 51 and 73 as well. Supplementary Table 12 (23 aggregators) is the sum of these rows: generation, absorption, the ratio as "Rate After Optimization", the ratio minus 85% as "Increase", and absorption minus 85% of generation. "Annual Power Generation" itself is not from this stream (observation 13).
- **Disclosure.** The paper does not say that the per-farm absorption rates were drawn at random. Its one Monte Carlo statement is about the thermal power regulation demand.
- Running and checking it: see "How to reproduce".

## Published vs generated values

Built from `compare.csv`. It shows the first and last five rows, the three rows not reproduced (1, 51, 73), and two of the 11 rows that need the 0.0013 offset (15, 20). All 120 rows are in `compare.csv`.

| Row | Wind Farm | Stream position | Published (%) | Generated, printed as round(x − 0.0013, 2) | Generated (exact) |
|---|---|---|---|---|---|
| 1 | Fujian Ningde Xiapu Offshore Wind Farm Area A | 120 | 90.92 (not reproduced) | 95.92 | 95.916961 |
| 2 | Fujian Ningde Xiapu Offshore Wind Farm Area C | 121 | 96.71 | 96.71 | 96.714822 |
| 3 | Fujian Ningde Xiapu Offshore Wind Farm Area D | 122 | 91.51 | 91.51 | 91.512031 |
| 4 | China Resources Power Lianjiang Offshore 700,000 kW Wind Farm Project | 123 | 89.64 | 89.64 | 89.640467 |
| 5 | Fujian Ningde Xiapu Offshore Wind Farm Area B | 124 | 90.70 | 90.70 | 90.701416 |
| 6 | Matsu Island Offshore Wind Project | 125 | 92.49 | 92.49 | 92.493970 |
| 15 | Fujian Pingtan Dalian Offshore Wind Farm | 134 | 97.13 | 97.13 | 97.136187 |
| 20 | Fujian Zhangpu Liu'ao Offshore Wind Farm Area F | 139 | 97.39 | 97.39 | 97.396039 |
| 51 | Jiangsu Rudong H14# Offshore Wind Farm Project | 170 | 93.75 (not reproduced) | 94.75 | 94.748079 |
| 73 | Jiangsu Dafeng H15 Offshore Wind Farm | 192 | 94.76 (not reproduced) | 96.75 | 96.753763 |
| 116 | Zhejiang Pingyang 1 Offshore Wind Farm | 235 | 95.15 | 95.15 | 95.152069 |
| 117 | Zhejiang Ruian 1 Offshore Wind Farm | 236 | 91.18 | 91.18 | 91.176951 |
| 118 | Zhejiang Cangnan 1 Offshore Wind Farm | 237 | 88.87 | 88.87 | 88.868844 |
| 119 | Zhejiang Cangnan 2 Offshore Wind Farm | 238 | 94.46 | 94.46 | 94.459251 |
| 120 | Zhejiang Cangnan 4 Offshore Wind Farm | 239 | 90.24 | 90.24 | 90.243996 |

## Figure 2 compared with Supplementary Table 11

Fig. 2g (one horizontal bar per wind farm: absorption, then "abandoned power") and Fig. 2h (a ring chart of rate intervals) are a raster image in the article PDF (page 4). Its axis tick labels are PDF text. `make_overlays.py` calibrates panel g from those labels only (x: "0" and "5000" GW·h; y: "20" and "120"). It reads each bar along the pixel row at its centre and writes `figure_comparison.csv`. One image pixel is 5.6 GW·h.

| Panel | Plotted | Table values | Agree | Tolerance |
|---|---|---|---|---|
| 2g, bar end (generation) and absorption end | 120 bars | 120 rows | 119 of 120 (117 of 117 reproduced rows; 2 of 3 other rows) | ±12 GW·h |
| 2h, farms per rate interval | 5 counts | 120 rates | 5 of 5 counts, with intervals (a, b] | exact |

- **Fig. 2g plots the table's values.** The median |difference| is 4.0 GW·h for the bar end and 1.5 GW·h for the absorption end. The one bar outside ±12 GW·h is row 7, whose bar end reads 18.8 GW·h longer than the table's generation (690.3 GW·h); its absorption end agrees. In row 1, the bar shows the printed 90.92%: the absorption end is at 467.0 GW·h, against 464.8 in the table and 490.4 for the drawn 95.92%. In rows 51 and 73, the printed and drawn values differ by only 5 and 10 GW·h of absorption, about one and two pixels, so the image cannot tell them apart.
- **Fig. 2h counts the table's values.** The ring chart prints 18, 35, 20, 28 and 19 farms in 88–90, 90–92, 92–94, 94–96 and 96–98%. The printed rates give exactly these counts when each interval includes its upper end. Row 67 (96.00%) is in "94–96%".

The article is licensed CC BY-NC-ND 4.0, so this repository does not include an image built from the published figure. `overlays/figure_2g_replot.png` draws Table 11's values as bars and adds, as short marks, the bar ends measured on the published Fig. 2g. No published pixels are in it. Running `make_overlays.py` with the article PDF in `sources/` also writes the overlay on the published panel locally (`sources/overlays_local/`).

## Figure overlays

Bars: Supplementary Table 11 (light cyan: absorption; light red: generation − absorption). Black mark: the bar end measured on the published Fig. 2g. Red mark: the measured absorption end, for rows whose rate the generator reproduces. Blue mark: the same for rows 1, 51 and 73.

![Fig. 2g: replotted from Supplementary Table 11, with the bar ends measured on the published figure](overlays/figure_2g_replot.png)

Fig. 2g of Xie et al. 2025 (CC BY-NC-ND 4.0), replotted from Supplementary Table 11 with bar ends measured on the published figure; no published image is reproduced.

## Supporting observations

`python checks.py` prints 13 numbered observations. In brief:

1. Supplementary Data 2, panel g): all 120 rows have the same generation, absorption and rate (as a fraction) as Supplementary Table 11, in the same order.
2. Absorption = generation × printed rate / 100: 98 of 120 rows exactly to 0.01 MW·h, all within 0.0091 MW·h.
3. Plain `round(x, 2)` gives 106 of 117 claimed rows. The other 11 (rows 15, 20, 22, 23, 27, 32, 34, 64, 89, 96, 106) all have draws 0.00507 to 0.00619 above a multiple of 0.01, and each is printed 0.01 lower. Any shift from −0.00156 to −0.00119, or a scale factor from 0.9999837 to 0.9999878, makes all 117 equal.
4–6. Rows 1, 51 and 73 are printed 5.00, 1.00 and 1.99 points below their draw.
7. The printed rates range from 88.69% to 97.52%, with mean 92.93%, as the text says.
8. 28 of 120 (23.3%) exceed 95% ("about 20%"); 20 (16.7%) are 96% or more ("~16%"); 74 lie in 90%–95%.
9. Generation ranges from 32.7 to 4613 GW·h and absorption from 31.2 to 4132 GW·h, as the text says.
10. Fig. 2h's five counts equal the printed rates with (a, b] intervals. The 120 draws as drawn (with rows 1, 51 and 73 unchanged) would give 18, 34, 19, 28, 21.
11. Supplementary Table 12: all 23 aggregator rows equal sums over consecutive runs of Table 11 rows, with "Increase" equal to rate − 85% and "Wind Power Absorption Increase" equal to absorption − 0.85 × generation.
12. Fig. 2g: 119 of 120 bars agree within ±12 GW·h.
13. "Annual Power Generation" has correlation −0.011 with draws 0–119, and at most 0.248 with any 120 consecutive draws 0–399.

## Not explained

- **The 0.0013 offset.** Eleven printed rates are 0.01 lower than plain rounding of the draw. Every one of them has a draw with third decimal 5 or 6 (0.00507–0.00619 above the lower value), and no row rounds the other way. A fixed shift of about −0.0013, or a scale factor of about 0.999986, fits all 117 rows. A scale factor could arise if the rate were recomputed as absorption ÷ a slightly different generation figure, but this was not verified. The replay uses the shift.
- **Rows 1, 51 and 73.** Their printed rates (90.92%, 93.75%, 94.76%) are not the draws at their stream positions (95.92%, 94.75%, 96.75%). Each differs from the draw by an amount in whole points or close to it (−5.00, −1.00, −1.99). The absorption column, Table 12, Supplementary Data 2 and Fig. 2g, h all use the printed values.
- **Draws 0–119.** The rates start at stream position 120. No printed column was found that uses the first 120 draws; the generation column does not (observation 13).
- **"Annual Power Generation".** It is not reproduced by this stream. The `rngdetect` screen of the generation column and of generation per MW of capacity (`screen/`) found no match (see "Open checks").
- **Fig. 2g, row 7.** The bar end reads 18.8 GW·h longer than the table, about three pixels. The absorption end agrees.

## Open checks

- `rngdetect` 0.6.1 CPU screens (outputs in `screen/`) found no match in the generation column and generation per MW of capacity (2 sequences), Supplementary Table 10 (4), Supplementary Table 12 (5), or Supplementary Data 3, 4 and 5 (82, 32 and 6 sequences). The screen of Supplementary Data 2 stopped at its 600 s per-file limit after 213 sequences, with no match up to then. Supplementary Data 1 (8,760 hourly rows) was not screened. Both could be split and screened again.
- The wind-farm capacities in Supplementary Tables 6–9 were read from the PDF only to form generation per MW for the screen. Their aggregator membership was not checked against the 23 runs found in observation 11.
- No earlier version (preprint, thesis or conference paper) was found in Europe PMC or Crossref.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-file screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- `uniform(88.65, 97.65)` in NumPy's legacy generator is `88.65 + 9.0 × random_sample()`, one 53-bit double from two 32-bit Mersenne Twister words. Each table row uses one double. MATLAB's `rng(42); rand` gives the same doubles. In Octave, `replay.m` loads the equivalent state from `mt19937_seed42_state.txt` (624 words of `RandomState(42)` and a final `1`).
- The screen's kit read printed values such as "90.70%" as 90.7, with a tolerance of 0.05. This repository keeps the printed text (`90.70`) and compares at two decimals throughout.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 44172_2025_563_MOESM1_ESM.pdf [page 32],  | `np.random.seed(42)`, then `88.6487 + 8.9998 * np.random.random_sample(170)` | `rng(42)`, then `88.6487 + 8.9998 * rand(170, 1)` | 121–169 | 49 of 49 |
| F2B1 | 44172_2025_563_MOESM1_ESM.pdf [page 33],  | `np.random.seed(42)`, then `88.648 + 9.002 * np.random.random_sample(240)` | `rng(42)`, then `88.648 + 9.002 * rand(240, 1)` | 193–239 | 47 of 47 |
| F2B2 | 44172_2025_563_MOESM1_ESM.pdf [page 33],  | `np.random.seed(42)`, then `88.653 + 8.994 * np.random.random_sample(192)` | `rng(42)`, then `88.653 + 8.994 * rand(192, 1)` | 177–191 | 15 of 15 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| File | Contents |
|---|---|
| `supplementary_table_11.csv` | Supplementary Table 11, all 120 rows, as printed |
| `supplementary_table_12.csv` | Supplementary Table 12, 23 aggregator rows, as printed |
| `supplementary_data_2_fig2g.csv` | Supplementary Data 2, sheet `fig.2`, panel g), rows 205–324 |
| `extract_table.py` | writes the three CSVs above from the Supplementary Information PDF and Supplementary Data 2 (in `sources/`) |
| `replay.py` | regenerates the rate column with NumPy and writes `compare.csv` |
| `replay.m`, `mt19937_seed42_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | row, wind farm, stream position, published, generated, diff for all 120 rows |
| `checks.py` | consistency checks (observations 1–13) |
| `make_overlays.py` | reads Fig. 2g from the article PDF, writes `figure_comparison.csv` and the replot |
| `figure_comparison.csv` | per bar of Fig. 2g: table and measured generation and absorption |
| `overlays/figure_2g_replot.png` | Fig. 2g replotted from the table, with the measured bar ends |
| `screen/` | `rngdetect` screen inputs and outputs for the columns the original screen did not report |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This research is supported by the Science and Technology Projects of the State Grid Corporation of China. (Project number: 4000-202317096A-1-1-ZN. Project name: Research and Demonstration of Key Technologies for Optimal Configuration and Co-ordinated Operation of OWP-Thermal Power-Energy Storage System)."
