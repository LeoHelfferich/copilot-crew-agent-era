1. **Treatment definition**
   - **DECISION: Restrict PRIMARY treatment to human-trailer channels only (Claude, Cursor, Codex, Aider, Copilot trailers authored by humans); analyze bot-PR repos in a separate secondary arm and exclude them from controls.**
   - Mixing human trailers with autonomous bot PRs violates treatment homogeneity: bot PRs mechanically inflate `Y1`, often reflect org-level installs rather than individual adoption, and lack a clean human adopter identity (breaking H3). Worse, GH Archive `PushEvent` commit messages disappear after ~7 Oct 2025 while `PullRequestEvent` does not, creating an artificial compositional break if pooled.

2. **Identification & functional form**
   - **DECISION: Use CS-style DiD with not-yet-treated + never-marked controls (matched or IPW-weighted on pre-period PR volume and team size), base period = mean(`g-6..g-1`), and PRIMARY estimator = Poisson QMLE / multiplicative ratio (Wooldridge ETWFE-Poisson or CS ratio) instead of `log(1+y)`.**
   - `log(1+y)` is scale-dependent and invalid as a percentage effect whenever zeros occur (Chen & Roth 2024)—acute in monthly repo counts and H3's split series. Poisson/ratio handles zeros cleanly, yields exact percentage effects, and pairs naturally with repo-clustered bootstrap CIs. Averaging `g-6..g-1` cuts baseline variance far better than noisy single-month `g-1` (still plot full event-study leads `e = -12..-1` to check `g-1` anticipation). Never-marked controls are necessary to identify `e = 6..12` given the short cohort span.

3. **Review-density moderator**
   - **DECISION: Replace `review:none` with GitHub Search API `review:approved` share, paired with a zero-API `git log` interdependence proxy (pre-period cross-contributor file co-editing via `git clone --filter=blob:none`).**
   - `review:none` misclassifies automated bot `COMMENTED` reviews as human review, risks unauthenticated Search API abuse limits/truncation, and conflates 1-approval branch rules with genuine cross-review. `review:approved` strips most bot noise (2 throttled queries/repo), while `--filter=blob:none` downloads trees without blobs (free, zero API quota), directly measuring Asgari et al.'s interdependence mechanism—plus `merge_author != pr_author` on merge-commit repos.

4. **Top threat & top robustness check**
   - **DECISION: Single biggest threat = endogenous adoption timing combined with silent AI contamination in controls/pre-period. Single most valuable robustness check = not-yet-treated-only CS-DiD over `e = 0..5`.**
   - Explicit trailer onset often coincides with unobserved project shocks (rewrites, sprints, turnover), while widespread silent AI use in never-marked controls attenuates or confounds estimates. Not-yet-treated-only compares repos selected into the exact same explicit-marker population, directly testing whether the effect snaps on at `g` rather than reflecting static treated-vs-never-marked selection.

5. **Highest-value new analysis (leadership angle)**
   - **DECISION: Stratify treatment by the first adopter's pre-period leadership role—Core Maintainer/Lead (top pre-period commit share or frequent PR merger) vs. Peripheral Contributor—tracking both peer-diffusion speed and H3 teammate-output spillovers.**
   - Measurable 100% free from pre-period `git log` and absent from Asgari et al. This tests a core engineering-leadership question: does visible lead adoption accelerate peer diffusion and stabilize team output, or does a lead's own coding surge crowd out review/mentoring bandwidth and depress teammates' PRs—versus peripheral adopters offloading unvetted AI PRs onto leads?

6. **Pre-registration changes (eligibility & hypotheses)**
   - **DECISION: Make five adjustments before pre-registration:**
     - **Cap `g` at `2025-02..2025-09`** (`PushEvent` commit messages vanish ~7 Oct 2025, right-truncating trailer discovery in Oct–Dec).
     - **Sample never-marked controls from 2024 GH Archive**, not 2025, to prevent post-treatment survival/activity conditioning.
     - **Tighten screens**: require ≥3 distinct pre-period humans (or pre-register `2–3` vs `4+`) and ≥50% of first-parent commits matching the PR regex (blocks workflow-switch artifacts).
     - **Fix H3's mechanical `e=0` spike**: evaluate H3 on `e = 1..12` and benchmark adopters against matched control developers active in month `g`.
     - **Make `Y2` (human PRs) primary for H1** and demote **H4 (reverts/PR)** to exploratory (reverts are ~0.5–1% of PRs, severely underpowered).
