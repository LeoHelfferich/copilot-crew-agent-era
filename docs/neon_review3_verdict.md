1) **DECISION: Lead with pre-registered Pool A (NYT e0..5: +1.0% [−5.0%, +8.1%]); reject the expanded pool's +9.3% as not credible.**
   - **Headline:** *"Across 2,094 public GitHub teams, adopting trailer-marked AI coding tools has no detectable short-run effect on merged PRs (+1.0%, 95% CI [−5.0%, +8.1%] over months 0–5; placebo +1.1% [−2.9%, +5.2%]), whereas naive comparisons to non-adopters manufacture a +43% to +70% selection illusion."*
   - **Why +9.3% fails:** Mixing GH-Archive-discovered early adopters (Pool A) with 2024-sampled, git-cloned late adopters breaks sampling symmetry—producing an instant +10% jump at e0 and a monotonic drift to +44% at e11 mirroring the never-marked bias. Inside the symmetric discovery-free frame (n=134 vs. 893), the estimate collapses back to a null (+4.1% [−5.9%, +12.5%]).

2) **DECISION: Month 12 is only partially answered—enough to push back against a −22% collapse, not enough to claim a positive long-run gain.**
   - **What we may say:** Even as second-human diffusion reaches 71% by month 12, both symmetric NYT designs place the paper's −22% well outside their 95% CIs at e0..11 (Pool A: +10.5% [−0.1%, +25.9%]; discovery-free: +6.6% [−6.6%, +16.8%]).
   - **What we may not say:** Do not claim a month-12 productivity boost. Pool A's e6..11 (+20.9%) rests on ~28 controls, and discovery-free has only n=134 treated with a noisy −8.9% [−21%, +2%] placebo showing early-vs-late momentum drift.

3) **DECISION: YES—report proudly as a disciplined short-run null paired with a major methodological contribution.**
   - **Exact contribution:** (a) A well-powered, clean-placebo null over months 0–5 ruling out the paper's −7% to −11% average drop (and teammate drag: −0.8% [−7.5%, +8.2%]) in active OSS teams despite genuine diffusion (54% by 6 months); (b) proof that never-adopter comparisons generate a massive positive bias (+69.5% in Pool A; +43%, placebo −29% even in a discovery-free random frame), demonstrating endogenous adoption-into-growth selection rather than a GH Archive artifact.

4) **DECISION: Run ONE final extension—apply Pool A's exact GH Archive marker-push discovery through 2026-10.**
   - This restores detection symmetry (fixing the expanded pool's frame mismatch), replaces the 28-control cliff at e11 with large-N late-adopter controls, and tests whether 1-year cohort gaps pass the placebo check. If that placebo fails, declare e6..11 unidentified by NYT and freeze.

5) **DECISION: State unobserved non-trailer AI usage (treatment-measurement attenuation) as the single most important limitation.**
   - We observe commit trailers, not total AI use. Because "not-yet-marked" controls likely include teams already using unmarked AI tools (autocomplete/chat), we identify the incremental effect of visible trailer-marked adoption over background AI use—attenuating any true positive or negative effect toward zero.
