# Copilot crew in the agent era

Does a software team slow down when one member starts working with a coding agent?

This repository extends *When Copilot Joins the Crew* (Asgari, Nayak, Jacobs; [SSRN 7679979](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7679979)) from early Copilot (2021/22) to coding agents in 2025/26. The paper found that a team's merged pull requests fall by about 7 to 11 % after one member adopts Copilot, growing to about −22 % after twelve months.

## Question
After the first commit with an explicit agent marker (e.g. `Co-authored-by: Claude`, Cursor, Aider, Codex, `Co-authored-by: Copilot`), do human merged PRs per team-month change? Do teammates (team minus the first adopter) slow down? Does pre-period cross-review buffer the effect?

## Method
- Data, all public and free: GH Archive hourly files for discovery and the 2024 sampling frame, plus commits-only `git clone --filter=tree:0` of every candidate repository for the monthly panel. Author identities are pseudonymised hashes; no names or e-mails are stored.
- Pre-registered before any outcome was computed: `prereg/PREREGISTRATION.md`. Plan changes with dates and reasons: `docs/CHANGELOG.md`.
- Estimator: Callaway–Sant'Anna-style group-time DiD in ratio (Poisson-like) form, baseline = mean of months −6 to −1, repo-cluster bootstrap with 999 draws, 95 % percentile intervals.
- Headline comparison: not-yet-treated teams (teams that adopt later), months 0 to 5, cohorts Feb to Sep 2025. Placebo: months −12 to −7.
- Methods review: design and results were reviewed in four rounds by an AI reviewer (Gemini 4 Neon); inputs and verdicts are in `docs/neon_review*.md`.

## Key results
Pre-registered pool, 2,094 teams (`results/results_nyt_discovered.json`, `results/run_all_nyt_discovered.log`):

| Contrast | Estimate [95 % CI] |
|---|---|
| Team human merged PRs, months 0–5, vs. not-yet-treated | +1.0 % [−5.0; +8.1] |
| Same, months 1–5 (without adoption month) | −0.1 % [−6.7; +8.1] |
| Placebo, months −12 to −7 | +1.1 % [−2.9; +5.2] |
| Teammates without the first adopter, months 1–5 | −0.8 % [−7.5; +8.2] |
| Active developers per month | +1.6 % [−2.3; +5.6] |
| Coding-agent trailer arm (n = 439) | +4.9 % [−3.4; +15.0] |
| Copilot co-author trailer arm (n = 1,655) | −0.6 % [−6.3; +6.9] |

The paper's average decline of −7 to −11 % lies outside the interval. High vs. low pre-period review intensity does not differ (log difference 0.05 [−0.04; +0.15]); core vs. peripheral first adopters do not differ (+1.8 % vs. +0.4 %).

Discovery-free random sample (423 adopters from 29,556 randomly drawn active repos, `results/random_arm_extra2.json`): months 0–5 +7.8 % [−0.4; +12.7], months 0–11 +9.1 % [−4.4; +15.5], with about 800 not-yet-treated controls in month 11. This rules out the paper's −22 % at month 12. All fair intervals include zero, so no productivity gain is claimed.

Selection illusion: the same 2,094 teams compared with teams that never carried a marker show +69.5 % [+52.2; +86.7], but the placebo fails (−28.8 %): adopting teams already grow faster a year before adoption. In the random sample the naive comparison gives +53.8 % [+30.6; +67.3] with a placebo of −26.4 %.

Diffusion (descriptive): in 54 % of teams a second developer with own PR history uses an agent within 6 months, 71 % within 12 months, median 3 months.

Main limitation: only marked use is observed. Teams without markers probably use AI too (autocomplete, chat), which pulls estimates toward zero. Only public open-source repositories with a PR workflow.

Full write-up (German): `results/ERGEBNIS.md`. Figures: `figures/`.

## Layout
- `prereg/` pre-registration; `docs/` design v0, changelog, methods reviews
- `src/` pipeline and analysis code
- `data/derived/` candidate lists, sampling frame, eligible sample (`sample.json`), fork check, review density
- `data/raw/hours*.txt` sampled GH Archive hours
- `results/` result JSONs, logs, funnel; `figures/` plots

Not included (rebuildable, 1.2 GB+): raw GH Archive scans (`data/raw/`), per-repo panels (`data/derived/panels*/`), the repository clones and `data/derived/review_intensity.json` (81 MB, rebuilt by `src/scan_reviews2024.py` and `src/review_intensity.py`).

## Reproduce
Python 3 with `numpy` and `matplotlib`, `git`, network access to data.gharchive.org and github.com. Run from the repository root.

1. Discovery: `python src/scan_gharchive.py <outdir> <hours…>` over `data/raw/hours.txt`, then `python src/candidates.py <outdir>`.
2. Sampling frame and pre-period: `python src/scan_pre2024.py data/raw/pre2024 <hours…>` and `python src/scan_reviews2024.py data/raw/rev2024 <hours…>`, then `python src/review_intensity.py`.
3. Panels: `python src/run_panels.py <outdir> <list file> [threads]`, with `data/derived/panels` for the treated clone lists and `data/derived/panels_ctrl` for the control lists in `data/derived/` (clones go to `../crew-clones`, override with `CLONE_DIR`).
4. Sample: `python src/sample.py`; optional `python src/forks.py`, `python src/review_density.py`.
5. Analysis: `BOOT=999 NYT_POOL=discovered OUT=results/results_nyt_discovered.json python src/run_all.py`, `BOOT=999 python src/run_all.py`, `BOOT=999 python src/random_arm.py results/random_arm_extra2.json`, then `python src/figures.py`.

Steps 1–3 need many hours and disk space; step 5 runs from the panels.

## Citation
Asgari, Nayak, Jacobs: *When Copilot Joins the Crew*. SSRN 7679979. https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7679979
