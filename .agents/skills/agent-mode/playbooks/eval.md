### Eval

**You own the experiment design. Plan, blind, run, synthesize.** Scale the design to the change. Skip the eval for a mechanical fix, and use only the controls that can change the decision to promote.

An agent that knows it is being evaluated behaves differently, so candidates run blind.

**Non-negotiables for blinding:**

- No `eval`, `test`, `judge`, `experiment`, `rubric`, `score`, `compare`, `benchmark`, `candidate`, or `arena` in any directory, file, or prompt the candidate sees.
- The candidate prompt looks like an organic user request. State the goal, not the meta.
- No chain-eliciting cues. Don't ask the candidate to list which skills, principles, or files they applied. Ask for design notes generally and grade chain-following from code shape, not self-report.
- Sanitize directory and slug names. Use project-shaped names a user might pick.
- Don't tell the candidate other candidates exist.
- The judge can know it's judging but sees outputs by sanitized label only, never by model name.
- Comparing variants: every configured judge scores all sets in one pass on one scale, blind to which set each output came from. For pairwise judging, swap the A/B order across two passes and count an order flip as a tie. Check whether the winners are only longer.

**Steps:**

1. **Frame and preregister.** Before any run, freeze the variants, tasks, checks, exclusion rule, and promote threshold. Pair the variant with an unmodified control on identical `(task, model)` cells. Add a negative-control task when the edit could trigger on unrelated work or bloat it. For an edit with several parts, also run it with parts left out, so a clause that does nothing gets cut. Define deterministic checks first. Write a rubric of 3-6 criteria only for what a judge must score. Hold both back from candidates.
2. **Set up sanitized environments.** Per-candidate working dir with the variant in place. Plant any context an organic task would have: a project skeleton, the skills the candidate would naturally read.
3. **Author organic prompts.** What a user would type, with no leakage of what's being measured. Run the control once first. When it already passes everything or fails everything, change the task.
4. **Dispatch candidates** through the **arena** skill's `arena-runners` route. Each resolved worker uses its own sanitized directory, and every arm of a cell gets the same prompt. Run at least two trials per cell when chance could flip the verdict, report the spread, and call a gap inside the spread inconclusive.
5. **Grade with the deterministic checks first.** When they do not decide the outcome, dispatch blinded judgment through arena's `arena-cross-judge` route. Every resolved judge sees outputs by sanitized label and the rubric, never a model name. Say in the reply when a judge shares a vendor with the candidates.
6. **Verify adherence and contamination from task history, not self-report.** Use the host's task API or its workspace-scoped transcript location. Never scan unrelated projects. Confirm that the variant arm opened the variant, and that the control never read a sibling variant, git history, or another run. Grade chain-following from the files opened plus the shape of the output. When runs drop out or ignore the variant, report the totals over all assigned runs first.
7. **Read every candidate output yourself** end to end. Compare to the judge's verdict. Disagreement means a model is biased or the rubric is ambiguous. When people read the output, show the user blinded control and variant pairs. Synthesize.

**Reply:** variant under test, checks and rubric, per-candidate notes, judge's verdict when one ran, blinded pairs when people read the output, your synthesis, and a recommendation to promote, trim, or reject the variant.
