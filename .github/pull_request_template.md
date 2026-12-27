# Pull Request description template

> To copy into a **PR from the team fork to its main**. Replace the number below with that of **the Issue of this same repository**.

## Related Issue

Closes #123

**Note:** #123 is an EXAMPLE. Do not leave this number if it is not the real Issue's number.

## Developer and reviewer

- Developer: @developer
- Requested reviewer: @reviewer (different from the Developer)

## What this PR changes

- [Feature delivered]
- [Files changed and why]
- [Change deliberately not included]

## Validation

- [ ] I ran `bash scripts/check.sh` and `bash scripts/run.sh sample`, or I explained why this is not possible yet.
- [ ] I compared the outputs with the Issue's criteria.
- [ ] The changed paths match the need.
- [ ] No sensitive data / no password is published.
- [ ] My code contains no hardcoded market values.

**Observed result / command:** [fill in honestly]

## For the reviewer

- Points to examine: [calculation / data / regression / scope]
- Known limitations or blockers: [to be completed]

## Before merge

- [ ] Real review received.
- [ ] Fixes only for a real defect.
- [ ] Acceptance criteria met.
- [ ] Target confirmed: the team's `main`.