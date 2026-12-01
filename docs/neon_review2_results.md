1. **Headline estimate & never-marked pre-trend**
   - **DECISION:** Lead with **NOT-YET-TREATED only (`e0..5`)** (+1.0% [−5.2%, +9.3%]; `e1..5` −0.1% [−5.9%, +6.4%]); reject ALL-controls as confounded.
   - Never-marked controls fail parallel trends (−28.5% placebo; −37% to +87% monotone divergence) because faster-growing teams both adopt AI earlier and cross the marker-detection threshold sooner, leaving stagnating repos never-marked. Pooling masks this in `e−12..−7` (where not-yet-treated controls dominate), then explodes post-adoption (+8.6% to +80%) as not-yet-treated cohorts exhaust and never-marked weight rises.

2. **Fairness & allowed wording of the 6-month claim**
   - **DECISION:** Fair **pending 999-draw CIs**, provided `e1..5` appears alongside `e0..5` and scope caveats are explicit.
   - **Allowed wording:** *"Over the first six months after a team's first marked AI-assisted PR (`e0..5`), we detect no slowdown in human merged PRs (+1.0%, 95% CI [−5.2%, +9.3%]; `e1..5` excluding the mechanical adoption-month bump: −0.1% [−5.9%, +6.4%]), placing a −7% to −11% average decline outside the 95% CI. This estimate is local to early-vs-late marked adopters over six months and cannot rule out month-12 slowdowns, modest teammate spillovers (−0.8% [−6.9%, +6.3%]), or attenuation from unmarked AI use in control months."*

3. **The "selection illusion" as a secondary finding**
   - **DECISION:** **Yes—report prominently** as a core methodological finding.
   - Showing that naive never-marked (+53.8%) and pooled ALL-control (+27.8%, despite a deceptively flat −1.7% placebo) designs fabricate huge spurious gains—which vanish (+1.0%) alongside active-human growth (+29.7% → +1.2%) under not-yet-treated controls—is a major caution against observational GitHub comparisons. Frame it accurately as **differential growth selection plus detection-hazard bias**.

4. **Leading arm: coding-agent vs. pooled**
   - **DECISION:** **Lead with pre-registered pooled (`n=2,103`)**, paired immediately with the channel split in the main table.
   - Switching headlines post-hoc to `n=439` sacrifices pre-registration discipline and precision (`e1..5` CI spans [−4.4%, +19.2%]). Leading with pooled while displaying coding-agent (+4.9% [−2.9%, +15.2%]) and Copilot-trailer (−0.5% [−5.5%, +7.2%]) side-by-side proves neither arm slows down and coding-agent leans slightly positive.

5. **Descriptive diffusion pattern**
   - **DECISION:** **Yes—report strictly as descriptive**, with the mechanical at-risk-pool caveat front and center.
   - **Caveat:** Core authors merge far more PRs than peripheral ones. When a peripheral author adopts first, all high-velocity core authors remain at risk—mechanically inflating 6-month second-adopter hazards—whereas core-first adoption removes a top-velocity author from the remaining eligible pool. Thus this pattern cannot be interpreted as causal peripheral-to-core contagion.

6. **Publish now vs. one extra run**
   - **DECISION:** **Strong enough to report proudly after 999 bootstrap draws, but do ONE targeted run first** (also tabulate first-stage marked-PR share from existing clones to document dosage).
   - **The ONE run (~1–2 hours):** Pull **~400–600 2026-Q1/Q2 later-treated control repos** via GH Archive + git clones to extend the clean not-yet-treated DiD from `e0..5` to **`e0..11`**, directly testing the paper's month-12 (−22%) benchmark—the single objection that could most strengthen or overturn your conclusion.
