# Code Review guide - cheat sheet

**Reviewer:** a student other than the Developer.  
**Subject:** a real Pull Request of the team repository.

## Before commenting

- [ ] I know the Issue and its acceptance criteria.
- [ ] The PR targets `team main`, not the Starter.
- [ ] I opened **Files changed**.
- [ ] I can explain the changes and their consequences.
- [ ] The changed files are relevant and contain no secret.
- [ ] I observed an honest test, command or demo.

## Choosing a review outcome

**Comment**: question / non-blocking remark.

**Request changes**: the code misses a criterion, no longer runs, or carries a real risk.

**Approve**: the change is understood, checked and ready to be merged.

## Useful review example: no defect

> I compared the PR with the Issue criteria. base_100 starts at 100 and its last value equals 100 + period_return; I checked it by hand on [80, 100, 88]. check.sh passes on my machine. No blocking defect, I approve.

## Useful review example: fix needed

> relative_performance receives NVDA and NDX returns computed before alignment, so they may not cover the same dates. Can you call align_series before the calculation and add a test on the three_series fixture? I will check the same PR again.

## To avoid

- "LGTM" without inspection.
- Approving your own work.
- Requiring a fake fix to generate a commit.
- Merging into the instructor's Starter.
- Judging quality only by the number of commits.

See TD06 - Code Review in the course Starter for the full teaching contract.
