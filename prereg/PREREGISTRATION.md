# Pre-registration — "When the Agent Joins the Crew" (pilot)

Written 23 Nov 2026 **before any outcome was computed** on the study sample.
Only one repo panel (novuhq/novu, a known example from the feasibility check) was opened to test the parser.
Design v0 is in `docs/design_v0.md`; the review by Gemini 4 Neon is in `docs/neon_review1_design.md`.
All six Neon decisions were adopted (listed as N1–N6 below).

## Research question
Asgari, Nayak & Jacobs (SSRN 7679979) find that when one member of a software team starts using early Copilot,
the *team's* merged PRs per month fall by ~7–11 % (coordination cost: teammates can no longer predict the adopter).
Their data end Nov 2022. Does the same happen in the **agent era (2025–2026)** when a team member starts committing
with an explicit coding-agent trailer, and does **cross-review** buffer it?

## Data (all free)
- Discovery: GH Archive hourly files, every 5th hour 15 Feb – 6 Oct 2025 (commit messages exist until ~7 Oct 2025).
  Repos with GitHub id < 865,955,556 (≈ created before Oct 2024).
- Never-marked control pool (N6): old repos with merged-PR events in GH Archive hours of Mar–Dec 2024 (every 61st hour).
- Panel: `git clone --bare --filter=tree:0` of each candidate, monthly from Sep 2022 to Oct 2026, default branch.
- Review counts: unauthenticated GitHub search API (`is:pr is:merged` and `review:approved`), pre-period only.
- Identities are pseudonymised (salted SHA-1); no names or e-mails are stored.

## Definitions
- **Treatment (primary, N1):** first month g with a *human-channel* agent trailer on the default branch
  (Claude: `Co-authored-by: Claude` / `noreply@anthropic.com` / "Generated with Claude Code"; Cursor trailer or
  cursoragent; Codex; Aider; `Co-authored-by: Copilot`), bounded below by product launch.
  Cohorts g ∈ 2025-02 … 2025-09 (N6).
- **Bot-PR arm (secondary):** repos whose first explicit agent signal is a merged PR authored by Copilot SWE agent,
  Jules, Devin or cursor[bot]. Analysed separately; never used as controls (N1).
- **Adopter:** earliest human author (or human co-author of an agent-authored commit) of a marker commit.
- **Y2 human merged PRs/month (primary outcome, N6):** unique PR numbers on first-parent history from
  "Merge pull request #N" or "… (#N)", authored by a non-bot. Y1 = all merged PRs (secondary).
- **Teammate PRs / adopter PRs:** Y2 split by whether the PR author is the adopter.
- Reverts per merged PR: exploratory (N6).

## Eligibility (12 months before g; for never-marked controls: Feb 2024 – Jan 2025)
1. Oldest commit in clone ≥ 12 months before g (clone starts Sep 2022).
2. ≥ 3 distinct humans over the 12 months, and ≥ 2 active humans in ≥ 6 of 12 months (N6).
3. ≥ 1 merged PR in ≥ 10 of 12 months.
4. ≥ 50 % of first-parent commits are PR merges (PR-based workflow, N6).
5. Not a fork (github.com page), default branch present.
6. Treated: no bot-PR signal before g (otherwise → bot arm or dropped). Never-marked: no agent marker or bot-PR
   signal through Oct 2026.
7. Activity through the outcome window is **not** required (no survival conditioning); months without commits = 0.

## Estimator (N2)
Callaway–Sant'Anna-style group-time effects in **ratio (Poisson-QMLE-like) form**:
ATT(g,e) = [ΣᵢY_{i,g+e} / ΣᵢB_i] / [Σ_c Y_{c,g+e} / Σ_c B_c(g)] − 1, with B = mean of months g−6…g−1.
Controls for (g,e): never-marked + not-yet-treated (cohort > g+e). Event-time aggregation weights = cohort size.
Headline: average of log-ratios over e = 0…12, reported as %; 95 % CI from 999 repo-cluster bootstrap draws.
Event-study leads e = −12…−7 (placebo, relative to the same base) and e = −6…−1 shown.

## Hypotheses (two-sided, α = 0.05)
- **H1:** Team human merged PRs change after the first explicit agent trailer (paper's direction: negative).
- **H2 (key moderator):** the effect is more negative in teams with low pre-period review density
  (share of merged PRs with an approving review, `review:approved`, split at the sample median) than high (N3).
  Secondary moderator: merged-by-someone-else share on merge-commit repos.
- **H3 (mechanism, new vs paper):** over e = 1…12 (N6), teammates' PRs fall relative to controls while the
  adopter's own PRs rise. Teammate-PR ATT compares treated team minus adopter vs. full control teams
  (conservative: removes one member from treated side; also reported with controls minus their top author).
- **H4 (leadership, new, N5):** the effect differs by the adopter's pre-period role: *core* (top-2 PR author or
  ≥ 25 % of pre-period human PRs) vs *peripheral* (others, incl. newcomers). Also: months until a second human uses
  a trailer (diffusion), core vs peripheral.

## Robustness (pre-specified)
R1 not-yet-treated-only controls, e = 0…5 (N4, the most important check). R2 never-marked-only controls.
R3 equal-weight per repo (normalised Y/B). R4 controls reweighted on pre-period PR-volume × team-size terciles.
R5 Y1 (incl. bot PRs). R6 drop repos with Claude-only vs other channels. R7 log(1+y) event study.

## Reporting rules
Nulls are reported as nulls. If H1's CI includes 0, the headline says so. Silent AI use in controls means we
estimate the effect of *explicit* agent use relative to teams that may use AI silently (bias toward 0).
Plan changes after this point are logged in `docs/CHANGELOG.md` with date and reason.
