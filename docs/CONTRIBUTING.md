# Contributing to MarketPulse IF5-T04

## Workflow

1. **Issue:** every change starts with an Issue (need, scope, acceptance criteria, Developer, planned reviewer).
2. **Roles:** one person opens it, another codes it, a third one reviews it.
3. **Branch:** created from an up-to-date `main`, once the dependencies are merged.
4. **Pull Request:** targets `main` of the team repository and contains `Closes #n`.
5. **Review:** the reviewer reads Files changed, runs the checks and writes what was verified.
6. **Merge:** after approval and green CI, with a merge commit so that everyone's commits stay visible.
7. **Sync:** everyone updates `main` and runs the checks.

```bash
git switch main
git pull origin main
bash scripts/check.sh
```

## Naming

| Item | Format | Example |
|---|---|---|
| Feature branch | `feature/issue-n-name` | `feature/issue-12-base-100` |
| Fix branch | `fix/issue-n-name` | `fix/issue-30-cache` |
| Docs branch | `docs/issue-n-name` | `docs/issue-9-readme` |
| Commit and PR title | `type: description` | `feat: compute base-100 series` |

Types: `feat`, `fix`, `docs`, `test`, `ci`, `chore`, `style`. Never use messages such as "update" or "final".

## Roles and review rotation

| Block | Issues opened by | Coded by | Reviewed by |
|---|---|---|---|
| A · Data | C | A | B |
| B · Analytics | D | B | C |
| C · Dashboard | A | C | D |
| D · Integration | B | D | A |

A1 and A11 are reviewed by the whole team.

## Rules

- Never push directly to `main`.
- Never approve your own Pull Request.
- Stage files by name and read the diff before committing.
- No secret, password or private school data in the repository.
- Reviews are answered within 24 hours.
- See [REVIEW_GUIDE.md](REVIEW_GUIDE.md) for review outcomes and examples.

## Resolving a conflict

```bash
git switch my-branch
git merge main
```

1. Open each conflicting file and keep the correct content.
2. Remove the `<<<<<<<`, `=======` and `>>>>>>>` markers.
3. Run `git add <file>`, then `git commit`.
4. Run `bash scripts/check.sh`, then `git push`.
5. Explain the choice in a Pull Request comment.


## Repository settings

Settings are managed by the repository owner (@orel949).

| Setting | Value |
|---|---|
| Protected branch | `main` |
| Pull Request required | Yes, with 1 approval |
| Stale approvals | Dismissed on new commits |
| Required status checks | `lint`, `test` |
| Bypassing the rules | Not allowed |
| Merge method | Merge commits only |
| Head branches | Deleted automatically after merge |
| Labels | data, analytics, dashboard, ci, documentation, test, bug, accessibility, duplicate, enhancement, good first issue, help wanted, invalid, question, wontfix |
| Milestones | M0 to M5 |
| Project board | To do, In progress, In review, Done |

![Branch protection](img/branch-protection.png)
![Merge settings](img/merge-settings.png)
![Labels](img/labels.png)
![Milestones](img/milestones.png)
![Project board](img/project-board.png)
