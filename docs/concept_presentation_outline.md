# Concept presentation: outline (Tue, 15 Dec 2026, 11:00–12:45, SW301, 10 min)

Also upload the slides as PDF to Moodle (deadline 10 Jan 2027, 23:59). Each slide covers one of the 8 assessment criteria.
Status: final concept version after the review on 13 Dec 2026 (12 slides, reading text ≥ 32 px for the projector).

| # | Slide | Content | Chart / table | Speaker | Time |
|---|---|---|---|---|---|
| 1 | Title | “When and where are trains late?”, Group 37, **Marc Stump, Ayushan Ahilan**; late = ≥ 3 min | – | Ayushan | 0:25 |
| 2 | Outline | Background · question · data · integration · methods · results · plan | – | Ayushan | 0:22 |
| 3 | Background | Punctuality is reported as one national number; one average hides regional and time differences; SBB threshold 3 min | – | Ayushan | 0:53 |
| 4 | Research question | Research question + H1 (peak effect differs between regions), H2 (train type and operator matter most), H3 (rain matters only slightly) | – | Ayushan | 0:56 |
| 5 | Data | 3 sources via APIs; 5 Oct – 15 Nov 2026, six full weeks; 6.73 M train stops, 31,095 stations, 103,200 hourly weather values | 3 source cards | Ayushan | 0:55 |
| 6 | Database & integration | SQLite tables with their key columns (stops, stations, weather → analysis), joins on `bpuic` and `bpuic` + hour; rows left: 6.73 M → 5.76 M after cleaning → 5.76 M + stations → 1.30 M + weather | `outputs/slide_chart_integration_funnel.png` | Marc | 1:02 |
| 7 | Methods – and why | EDA, models (logistic regression, random forest, gradient boosting vs. baseline), testing on later weeks, comparison per region and time; each with its reason | 2×2 cards | Marc | 1:01 |
| 8 | How we judge a model | Test week: 8 % late → “always on time” is 92 % correct but finds no late train; precision, recall, ROC-AUC, PR-AUC (guessing = 0.08) | – | Marc | 1:00 |
| 9 | First results | German-speaking 5.5 % vs. Romandy 8.6 % late; peak odds ratio 1.79 vs. 1.19; region difference p < 0.001 | `outputs/slide_chart_delay_by_hour.png` | Marc | 1:07 |
| 10 | Delays are passed on | 81 % of late arrivals were already late at the stop before; ROC-AUC 0.73 → 0.95 with the previous delay (short-term forecast only) | `outputs/slide_chart_inherited_delay.png` | Marc | 0:50 |
| 11 | Where we stand | H1 confirmed, H2 partly (in Romandy station size matters most), H3 not confirmed (8.8 % late with rain vs. 5.2 % without); limits; next steps until 10 Jan | – | Ayushan | 0:52 |
| 12 | Questions | Thank you, sources, GitHub link | – | both | 0:08 |

Total ≈ 9:31 at 125 words per minute (Ayushan ≈ 4:23, Marc ≈ 5:00).

**Wording rules:** values of the test week (8.2 % late, baseline accuracy 0.918) are always labelled “test week”; overall values (6.1 %) “all 6 weeks”. An odds ratio is always described with “odds”, never as “chance” or “times more delays”.

**Note on H1:** originally H1 was “peak hours increase the risk more strongly in Romandy”. The data shows the opposite; H1 was rephrased without a direction (documented in `docs/AI_usage.md`).

**Tips:** speak freely (criterion 7), consistent slide design, axis labels and sources on every chart (criterion 8), balanced speaking time.
