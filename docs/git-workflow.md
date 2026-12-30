# Git workflow

[Project](../README.md) | [Progress](../PROGRESS.md) | [Development rules](../AGENTS.md)

Keep main stable and tested. Use one descriptive branch per module and small conventional commits for reviewable checkpoints. A commit records local history. A push shares that history on GitHub. A merge changes the target branch. Obtain explicit approval for each operation.

## Start or resume

```powershell
git rev-parse --show-toplevel
git remote -v
git status -sb
git log -5 --oneline
git branch -vv
```

Check the root and origin against the intended [AI Pulse repository](https://github.com/yarradharani2007/AI-Pulse). Resume the existing branch for unfinished work. Preserve uncommitted files and resolve unexpected changes before switching branches.

For a new approved module, start from a clean working tree after the previous pull request has merged. For example, the future AI service foundation could start with these commands.

```powershell
git switch main
git pull --ff-only origin main
git switch -c feature/ai-service-setup
```

A fast-forward update stops if histories have diverged. Inspect both histories before deciding how to reconcile them. Never force-push or reset existing history.

## Review a checkpoint

Run the checks appropriate to the task and record outcomes in PROGRESS.md. Inspect untracked files separately because a plain diff omits them. This example covers the two Phase 0 documentation tasks together.

```powershell
git status -sb -uall
git --no-pager diff
git add -- ROADMAP.md PROGRESS.md README.md AGENTS.md docs/architecture/overview.md docs/git-workflow.md
git --no-pager diff --cached
git diff --cached --check
```

Check the staged list for unrelated changes, secrets and generated files. Fix any issues before committing. Use a type, optional scope and short action, such as `feat(ai): ingest RSS feeds` or `test(ai): cover duplicate articles`.

## Save and share after approval

```powershell
git commit -m "docs: add roadmap, progress log and architecture and Git guides"
git push -u origin chore/project-initialization
git status -sb
```

Use the actual branch name for other modules. The first push with -u sets the upstream for later pushes. If GitHub denies access, check the remote and signed-in account. If the remote has newer commits, fetch and review them before integrating changes.

## Review and merge

1. On GitHub open a pull request with main as base and the feature branch as compare. Describe scope, executed checks, known limitations and deferred work.
2. Review Files changed against the task list. For Phase 0, check the documentation links, rendered Mermaid diagrams, ignore rules and absence of secrets. Review available checks and report any checks that have yet to be configured.
3. Resolve feedback, repeat affected checks and obtain merge approval. A merge commit preserves individual checkpoint hashes. Squash merging condenses the branch into a new commit, so record that hash if selected.
4. After merging, verify the result on GitHub. With a clean working tree, switch to main and run `git pull --ff-only origin main`. Check status and recent history before proposing the next task.
