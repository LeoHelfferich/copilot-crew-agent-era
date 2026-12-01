# Design v0 (before Neon review) — agent-era extension of "When Copilot Joins the Crew"

Paper: Asgari, Nayak, Jacobs, SSRN 7679979. 556 teams (6,801 repos), GH Archive to Nov 2022, classifier detects
early Copilot use by one member; team merged PRs/month drop ~11% (3.6 of ~32), growing to ~7 PRs after 12 months;
stronger in large/interdependent/time-zone-spread teams; weaker with dense cross-review. Observational.

## Constraints
Free only: GH Archive hourly files (data.gharchive.org), `git clone --filter=tree:0` (commits only, no API quota),
unauthenticated GitHub search API (10 req/min) for review counts. No BigQuery billing, no paid API, no GPU.
GH Archive PushEvents lose commit messages after ~7 Oct 2025, so discovery uses Feb 15 – Oct 6 2025 hours;
outcomes and full marker history come from git log through Nov 2026 (no cutoff problem for the panel itself).

## Discovery
Every 5th hour, 15 Feb – 6 Oct 2025 (1,124 hours). Keep repos with repo id < 865,955,556 (= created before
~1 Oct 2024, calibrated from CreateEvent ids) that pushed a commit with an explicit agent marker
(Claude trailer / noreply@anthropic.com / "Generated with Claude Code"; Cursor trailer/cursoragent; Codex; Aider;
"Co-authored-by: Copilot") or had a PR opened by Copilot SWE / Jules / Devin / cursor[bot].
Control pool: old repos (same id filter) with merged-PR events in sampled hours, random sample.

## Panel (git log on default branch, monthly, Sep 2022 – Oct 2026)
- Outcome Y1: merged PRs/month = unique PR numbers on first-parent history ("Merge pull request #N" or "... (#N)").
- Y2: human PRs only (PR author not a bot). Y3: reverts per month (rework proxy). Y4: active humans/month.
- Humans: distinct author identities (pseudonymised hashes), bot/agent accounts dropped.
- Treatment month g = first month with an explicit agent marker on the default branch (any channel), bounded below
  by product launch (backdated dates ignored). Channel of first marker recorded (claude / cursor / copilot / bot-PR).
- Adopter = earliest human author of a marker commit.

## Eligibility (Asgari-like, on the 12 months before g)
first commit ≥ 12 months before g; ≥2 active humans in ≥6 of 12 months; ≥1 merged PR in ≥10 of 12 months;
non-fork (checked on github.com page); g between 2025-02 and 2025-12.
Never-explicitly-marked controls: same screens over 2024-02..2025-01, and no marker ever through Nov 2026.

## Estimation
Callaway–Sant'Anna-style group-time ATT, implemented by hand: for cohort g, event time e,
ATT(g,e) = mean_treated[Y_{g+e} − Ybar_{g−6..g−1}] − mean_controls[same], controls = not-yet-treated by g+e
plus never-marked. Y = log(1+merged PRs). Aggregate e = 0..12 weighted by cohort size; pre-trend placebo e = −12..−7.
Cluster (repo) bootstrap, 999 draws, 95% percentile CIs. Robustness: never-treated-only controls; Poisson ratio;
drop cohorts with < 5 repos; excluding bot-authored PRs from Y.

## Hypotheses (two-sided)
H1 Team merged PRs after first explicit agent marker change (paper: −7..−11%).
H2 Moderator: effect is more negative in teams with low pre-period review density
   (share of merged PRs with ≥1 review, via GitHub search `review:none`) than with high density.
H3 Mechanism: adopter's own PRs rise; teammates' PRs fall (team-split decomposition — new vs paper).
H4 Reverts per merged PR rise after adoption.
Exploratory: channel (trailer vs bot-PR), "lone adopter" vs ≥2 adopters within 3 months, team size.

## Known threats
Silent AI use in controls and pre-period (attenuates toward 0; we estimate effect of *explicit* agent use);
selection of adopters (pre-trend check, not-yet-treated controls); squash vs merge workflows; PR number regex
false positives; repos that changed default branch; shallow clone since 2022-09.
