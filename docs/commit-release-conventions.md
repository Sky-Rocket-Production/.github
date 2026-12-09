# Commit and Release Conventions

Status: adopted. Applies to every repository in the Sky-Rocket-Production organisation.

Source of truth: this document. The conventions set here are the organisation's own
baseline; the additions that apply to it as a whole are in
[Organisation additions](#organisation-additions).

Siblings: [Repository Rules](repository-standards.md) ·
[Organisation Rules](organisation-standards.md).

These conventions support clear history and predictable releases across projects. A
project may document a justified variation where its ecosystem or release model requires
one.

## Commit messages

Use a Conventional Commit-style subject:

```text
<type>(<scope>): <imperative summary>
```

Common types include `feat`, `fix`, `docs`, `refactor`, `perf`, `test`, `build`, `ci`,
`chore`, and `revert`. Keep the subject concise, specific, and focused on one logical
change. A scope is required: it names the area of the repository the commit touches, so
the subject reads on its own without the diff. Choose the area the change mostly belongs
to when it spans more than one.

Each commit MUST include a body with these headings:

```text
Work done
- What changed.

Effect
- The direct effect of the change.

Benefits
- The value or reason for the change.

Files changed
- path/to/file, path/to/another-file
```

`Files changed` MUST list every changed file path exactly once. Do not substitute
directory names, wildcards, or a selection of only the main files.

A commit that has co-authors records them as `Co-authored-by: Name <email>` trailers in
the final block of the message, one per identity, because that trailer is the only position
Git and GitHub read a co-author from. A commit with no co-authors carries no trailer and
says nothing about them. A heading that lists the same names states one fact twice, so the
body ends at `Files changed`.

Describe the actual change and its impact; do not claim tests, benefits, or files that do
not apply or were not verified. Keep commits atomic and avoid mixing unrelated changes.
When practical, validate a commit before publishing it.

## Organisation additions

- A commit MUST be understandable without the branch name. State the repository scope
  when a cross-repository change is committed on one side only.
- A commit that changes an artifact consumed by another repository MUST name the consumer
  and the contract version in its `Effect` section.
- A co-author is an identity that contributed to the commit: someone who wrote part of the
  change, or an automation identity whose own work the commit publishes. Record it as a
  `Co-authored-by:` trailer, never as the author, so the author stays the identity that did
  the work. A tool that merely ran, a workflow runner, and a reviewer who approved are not
  co-authors unless they contributed to the change itself.
- A co-author trailer the platform adds is kept. A squash merge writes the commit that
  lands on the default branch and appends a `Co-authored-by:` trailer for the branch
  author; that message is the published one and is not rewritten afterwards, so the
  identity that signed the branch stands beside the identity the commit publishes.
- If a change was made partly by hand and partly by a workflow, commit it once: the author
  is the identity that did the work that matters, and the other contributor is a co-author.
- A `render`-style automation commit uses the subject
  `chore(<scope>): refresh <generated artifact>`, and touches only the paths its workflow
  declares.
- When history is being reshaped during a migration, the result MUST read as a natural
  sequence: each commit keeps a coherent subject and body, dates increase strictly, and no
  commit is left as a placeholder that the next one silently overwrites.

## Change grouping

- Group files by the logical change they implement, not by directory, file type, or a
  target number of files per commit.
- A commit SHOULD include the source, tests, documentation, and configuration needed to
  implement and verify one coherent behaviour or maintenance task.
- Split independently reviewable changes into separate commits, even when they touch the
  same area. Keep tightly coupled changes together when separating them would leave a
  commit incomplete or misleading.
- Do not split edits to one file arbitrarily. Separate them only when each change can be
  applied and understood independently; otherwise keep those edits together.
- Keep each commit focused; do not enforce a fixed total commit count.

## Change review and history

- Review the complete diff before publishing; include only files related to the intended
  change.
- Explain behaviour changes, compatibility impact, and important validation results in the
  change description.
- Do not rewrite shared or published history, force-push, or amend a published commit
  unless explicitly authorised and coordinated.
- Never include secrets, generated noise, or unrelated formatting churn in a change.
- Generated output MUST NOT be hand-edited. If a generated value is wrong, fix the
  generator, then let the scheduled workflow rewrite it.

## Changelog and versioning

- Projects that publish user-facing releases SHOULD maintain a changelog with concise
  entries for notable changes, fixes, and compatibility impacts.
- Keep release notes understandable to users; implementation details belong in commit
  history or technical documentation unless they affect usage.
- When a project uses semantic versioning, follow its compatibility policy: increment the
  major version for incompatible public changes, the minor version for backward-compatible
  functionality, and the patch version for backward-compatible fixes.
- Projects that do not publish versioned releases MAY use another documented release
  model. Do not add versioning ceremony where it provides no value.
- These shared rules follow `vMAJOR.MINOR.PATCH` tags and one `CHANGELOG.md` `## [X.Y.Z]`
  section per release.
- A change to the shared rules is a **major** or **minor** event depending on whether it
  forces a change in a consuming repository. Record the impact in the changelog entry.

## Release process

- Document how to validate, version, tag, package, and publish a release when those steps
  are part of the project.
- Release artifacts MUST correspond to reviewed source and a clearly identified revision.
- Use stable, traceable tags and release notes. Do not move or replace published release
  tags without an explicit, documented reason.
- Automate repeatable release steps where appropriate, while keeping credentials out of
  source and limiting automation permissions.
- A repository that publishes no packaged artifact releases as a tag plus release notes cut
  by hand. Do not document a script or workflow that the repository does not contain; when
  release tooling is added, name it in the same change.
