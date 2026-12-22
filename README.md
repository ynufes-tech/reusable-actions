## ynufes-tech/reusable-actions

大学祭実行委員会での再利用可能なGitHub Actionsを集約したレポジトリです。


### pnpm security repairs

Call `.github/workflows/audit-repair.yml` at a reviewed commit from a schedule or a manual run on main. Grant contents write. Pin pnpm in package.json or pass the fallback-pnpm input. The workflow works in a temporary directory with only dependency files, disables install scripts and withholds GitHub credentials from pnpm.

The job tries targeted updates followed by pnpm audit --fix, which may introduce overrides across major versions. It keeps only improvements that pass frozen lockfile validation. A partial repair fails visibly. No improvement requires manual intervention. Clean runs create no commit.

The signed automation/audit-candidate commit is consumed by the organization's GitHub App. Only the App publishes the security PR and squash merges after the site's security CI passes. A failed audit, other failed checks, stale base, conflict or required review blocks merging.
