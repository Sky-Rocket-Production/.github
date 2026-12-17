# Organisation Rules

Status: adopted. Applies to the `Sky-Rocket-Production` organisation as a whole, and to
every repository in it.

Source of truth: this document. The platform configuration that enforces these rules is
read from GitHub, never copied here — see [Live state is read, not recorded](#live-state-is-read-not-recorded).

Siblings: [Repository Rules](repository-standards.md) ·
[Commit and Release Conventions](commit-release-conventions.md).

[Repository Rules](repository-standards.md) settles what one repository owes. This page
settles what only an organisation can settle: which repository owns a shared fact, how
repositories are found and bounded against each other, and how a platform setting is
applied and verified.

## One owner per shared fact

- Every fact that appears in more than one place has exactly one owning repository. The
  owner publishes it; every other place links to the publication.
- A shared file MUST NOT transcribe another repository's name, description, purpose,
  status, topics, or members as data. A list of repositories is read from the
  organisation listing; a list of members is read from the organisation membership. A
  hand-maintained copy of either is forbidden, because it is a second source of truth
  that no platform will keep honest.
- A shared page MAY present such a list when the list is generated from the owning
  source at read time, by a workflow that rewrites only the declared sections, refuses
  to write on an empty read, and fails the run when any other path changed. Generated
  and always current is not a copy; typed in by hand is.
- A generated section is an exception to "exclude generated output", not to this rule.
  It is regenerated from the owning source, so it stays true without a second edit.

## Branding

- The organisation has one avatar and one banner, held once, in the repository that
  publishes the organisation profile.
- No other repository ships a logo, wordmark, banner, or icon set, and none keeps an
  `assets/` folder for that purpose. A repository that needs a mark references the shared
  asset by URL; it does not copy, redraw, or restyle one.
- A shared asset is stored at a resolution at or above the largest size it is rendered at,
  so a consumer never upscales it.

## Finding a repository

- A repository that belongs to the project's published set carries the organisation's
  marker topic. Listings and inventories select on that topic, so a repository without it
  is invisible to them.
- Topics that describe what the repository is are added alongside the marker, one per
  concern, and are owned by that repository.
- Because membership is a topic on the repository itself, adding, renaming, re-scoping, or
  retiring a repository requires no change to any shared file.

## Boundaries between repositories

- A repository MUST NOT read or write another repository's working tree at run time.
- State is shared through a published artifact, a release, a package, or the GitHub API.
  The producing repository documents that contract; the consuming repository links to it.
- A cross-repository change committed on one side only MUST say so in its commit body, and
  MUST name the consumer in `Effect`.
- Shared automation is copied as a workflow shape, never fetched from another repository's
  tree.

## Platform settings

### Change a setting in a reviewable order

1. Change the rule first, in a pull request. State the setting, the new value, and the
   reason.
2. Apply it in the GitHub UI or with `gh api`.
3. Read it back and confirm it persisted before merging.

Step 3 is not ceremony. Several organisation booleans accept a `PATCH` and return `200 OK`
while keeping the old value; a setting read back unchanged is a setting that did not apply,
and the rule it backs is then unenforced rather than satisfied.

### A setting a plan cannot support

- A setting the current plan cannot apply is recorded as **not applied**, with the reason,
  and the rule it was meant to back stays in force as a review obligation instead.
- Never state a setting as applied because it was requested. An unapplied setting that is
  recorded is a known gap; one that is claimed is a false assurance.
- Revisit the list when the plan changes, because a plan limit is the only reason most of
  those rows exist.

### Baseline for every repository

Every repository starts with these, applied by the organisation or the repository's own
ruleset:

| Area | Rule |
| --- | --- |
| Default branch | Protected. No deletion, no force-push, no direct push, linear history only. |
| Signatures | Every commit on the default branch carries a verified signature. |
| Pull requests | Required, with review threads resolved before merge and stale reviews dismissed on push. Required approvals are set by who is available to review, not by a default. |
| Merge methods | Squash and rebase only. Merge commits are disabled, because they put a non-linear shape into a history the conventions assume is flat. |
| Delete branch on merge | Enabled. A merged branch is not a place to keep work. |
| Wiki, Projects, Discussions | Off unless a repository has a stated use for them. Documentation lives in the repository; one project board serves the organisation. |
| Secret scanning, push protection, dependency alerts | Enabled, by the organisation's security defaults so a new repository starts with them. |
| Web commit sign-off | Off. Sign-off is a DCO workflow; signed commits are the mechanism here. |

### Actions

- Only allowlisted actions run, and every `uses:` is pinned to a full commit SHA. A
  workflow that references an unpinned or unlisted action fails before its first job
  starts, with no step log to read — treat a workflow that never started as a pinning
  error first.
- A workflow declares `permissions:` itself, so the effective grant is visible in the file
  rather than inherited from an organisation default.
- An automation token is minted in a step or supplied as a secret. It never appears in the
  tree, and never in a log.
- A token minted from the workflow runtime cannot read organisation membership; a read of
  it returns an empty list rather than an error. A workflow that needs member data MUST
  use a credential with organisation read scope, and a workflow that cannot read its input
  MUST stop rather than publish a page built from an empty result.

### Signing and automated commits

- Automation commits under a fixed bot identity. A bot is never granted repository
  administration, and never pushes a branch other than the one its workflow declares.
- Verification is against the identity the commit is pushed as, not only against the key:
  a commit authored as a bot and signed with a human's key is unverified. Split the jobs —
  sign the branch commit so the branch verifies, and let the platform sign the merge it
  writes onto the default branch.
- A repository that runs automation reproduces the same identity set: the same app
  installation, the same secrets and variables, per repository. An app installed for all
  repositories covers a new repository without reinstalling; secrets and variables are
  per-repository and must be set again.

## How an automated change lands

A workflow cannot push the default branch, and no signature changes that. The pull-request
rule refuses any update that is not a pull request, and an app cannot be added as a bypass
actor. The route that works:

1. Commit on a throwaway branch, signed with the repository's signing key and authored as
   the bot identity.
2. Push that branch and open a pull request into the default branch.
3. Squash-merge it. The platform signs the commit it writes on merge, so the signature
   requirement is met without the workflow's own signature mattering for the merge.

Squash is the only working method for automation. Rebase is allowed by the ruleset but
unusable by a machine: the platform refuses to auto-sign a rebase merge. The squash writes
the commit that lands on the default branch and appends a `Co-authored-by:` trailer naming
the branch author. That trailer is kept: it is the one position a co-author is read from,
the merged message is the published one, and rewriting it after the merge would falsify a
published commit. The branch commit is authored by the human the signing key belongs to
rather than by the bot, because GitHub verifies a signature against the author and would
otherwise report an unknown key and leave the same identity on both sides.

The required-approval count is what makes step 3 possible without a human. Where the rules
require an approval, the same shape lands only after a person approves, which is the
correct outcome for a change that needs review.

An administrator token bypasses the ruleset. That bypass exists so a broken branch can be
recovered without disabling protection, and every use of it is visible in the audit log.

## Access

- Access is granted through a team, not repository by repository, as soon as there is more
  than one repository with different access needs or more than one person whose access
  changes. Removing a person is then one membership change instead of a per-repository
  audit.
- A new collaborator is a reader until a team or a repository grants more.
- Deleting issues, creating teams, and forking private repositories are off while the
  organisation is public-facing, because each either destroys or fragments shared state,
  or bypasses the security settings applied above.

## Live state is read, not recorded

This page states rules; it never records live values — no member list, no plan seat count,
no ruleset identifier, no app identifier, no secret name, no per-repository topic table.
Those are read from GitHub, which is the source of truth, and a copy here would be a second
one to keep true.

What a rule needs from the platform is verified at the moment it is applied: change the
rule, apply the setting, read it back. When a check has to be repeatable, it is a command in
a workflow, not a table in a document.

## Review trigger

Re-read this page when:

- a repository is created, so the baseline and the ruleset are applied again;
- a repository joins or leaves the published set, so its marker topic and its access are
  checked;
- the organisation changes plan, which makes some unapplied settings reachable and others
  newly unavailable;
- a member joins or leaves, which is when a team becomes worth creating;
- the way an automated change lands stops working, because a platform-side change has
  invalidated a step above.
