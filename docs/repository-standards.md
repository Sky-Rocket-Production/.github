# Repository Rules

Status: adopted. Applies to every repository in the Sky-Rocket-Production organisation.

Source of truth: this document. Every repository in the organisation follows this
baseline directly, and a departure from it is recorded as an exception per
[Exceptions](#exceptions).

Siblings: [Commit and Release Conventions](commit-release-conventions.md) ·
[Organisation Rules](organisation-standards.md).

The terms **MUST**, **SHOULD**, and **MAY** mark requirements, recommendations, and
optional practices. A documented, justified exception may adjust a requirement where
the baseline does not fit.

## Repository identity and documentation

- A repository MUST have a clear, maintained README that states its purpose and current status.
- The README MUST state which repository profile(s) it applies, and link to the shared
  rules rather than restating them.
- The README SHOULD cover audience, capabilities, prerequisites, setup or usage,
  validation steps, and links to deeper documentation.
- Setup and usage instructions MUST be reproducible and MUST NOT depend on undocumented local state.
- Badges and status claims MUST be accurate and kept current. A badge MAY be a rendered
  asset only when a scheduled job regenerates it from live data; branding artwork is not
  a badge and follows [Organisation Rules](organisation-standards.md).
- Documentation SHOULD live close to the feature or workflow it describes. Avoid
  duplicating instructions; link to a single source of truth.
- A repository MUST declare an appropriate license when it is intended to be reused or
  distributed. Do not imply permissions the license does not grant.
- Contribution, support, and security-reporting guidance SHOULD be provided when a
  project accepts external users or contributions.

## Structure and maintainability

- Keep the repository focused on a coherent purpose, and organise files so contributors
  can locate source, tests, documentation, and automation.
- Prefer conventional, descriptive names and the established conventions of the relevant
  ecosystem.
- Include only files needed to build, use, distribute, or maintain the project. Exclude
  generated output, local state, credentials, and unrelated artifacts unless the project
  has a documented reason to version them.
- Track the source of generated or vendored content and document how it is updated.
  Every generated file MUST name the command or workflow that regenerates it.
- Branding artwork MUST NOT be carried by a repository. One repository holds it for the
  whole organisation, and every other repository references it; see
  [Organisation Rules](organisation-standards.md).
- Keep configuration and automation understandable, repeatable, and consistent with
  documented workflows.
- A repository MUST follow [The shared file tree](#the-shared-file-tree) and
  [The structure of each file](#the-structure-of-each-file). Those sections turn this
  requirement into something checkable — which entries exist at the root, what each one
  holds, and in what order its content appears.

## Quality and validation

- Document the commands needed to install, build, run, and validate the project.
- Changes SHOULD be validated with the narrowest relevant check, and with broader checks
  when the change affects shared behaviour.
- Projects with automated checks SHOULD run them in CI on relevant changes. CI MUST
  report failures clearly and SHOULD use least-privilege permissions.
- Tests and checks MUST verify behaviour that matters to users; never present a skipped
  or unavailable check as a success.
- Changes that affect user-facing behaviour, setup, compatibility, or operations MUST
  update the corresponding documentation.

## Security, privacy, and dependencies

- Never commit credentials, private keys, access tokens, personal data, or other secrets.
  Use an appropriate secret-management mechanism.
- Request only the permissions and data necessary for the project's purpose. Avoid
  collecting, logging, or retaining sensitive data without a documented need.
- Use dependencies from trustworthy sources, keep them and their licenses visible, and
  update them through a reviewable process.
- Validate untrusted input at relevant boundaries and handle failures explicitly; do not
  silently convert an error into a success.
- Do not print secret material in CI logs. Automation that authenticates to the GitHub API
  MUST receive its token from the workflow environment, never from a file in the repository.
- Document a way to report security issues privately when the project is distributed or
  accepts external reports.

## Changes and maintenance

- Keep each change focused, reviewable, and consistent with the project's stated purpose.
- Preserve existing behaviour unless the change is intentional and documented.
- Do not rewrite published history or remove user data as routine maintenance.
- Record user-visible changes and follow
  [Commit and Release Conventions](commit-release-conventions.md).
- Revisit outdated setup steps, links, dependencies, and automated workflows as part of
  ongoing maintenance.

## Profiles

A profile adds requirements that depend on what a project does or how it is distributed.
Profiles complement the sections above; they do not make every repository follow the same
layout or technology choices.

Select one or more profiles that match the repository's purpose. A project that both
publishes a reusable package and runs an application applies both.

| Profile | Additional concerns to document and validate |
| --- | --- |
| Application or service | Runtime and configuration, setup and operation, user data, deployment, and recovery where applicable. |
| Library or package | Supported runtimes, public API, compatibility policy, packaging, and consumer-facing examples. |
| Command-line or developer tool | Installation, supported environments, command usage, exit behaviour, and safe handling of local files. |
| Documentation or content | Intended audience, source format, contribution workflow, publication process, and link or content checks. |
| Automation or CI | Trigger conditions, permissions, secrets, side effects, failure reporting, and safe reruns. |
| Plugin, extension, or integration | Host compatibility, permissions, external interfaces, installation, and version constraints. |
| Data or media collection | Provenance, format, licensing, privacy, integrity, and regeneration or update procedures. |

Profiles are starting points, not exhaustive checklists. Add only the requirements needed
to make a particular project understandable, safe, and maintainable.

Every repository states its assigned profiles in its own README, and the choice is made in
that repository. No shared document keeps a roster: a repository's purpose, scope, and
profiles change with the repository, and recording them centrally creates a second place
to edit whenever a repository is added, renamed, or re-scoped.

## Repository-wide rules

These extend the sections above for every repository in the organisation.

- **Cross-repository boundaries.** A repository MUST NOT reach into another repository's
  working tree. Share state through a published artifact, a release, or the GitHub API,
  and document the contract in the producing repository.
- **Findability marker.** A repository that belongs to the project's published set MUST
  carry the organisation's marker topic, so that listings and inventories select on it. A
  repository without the topic MUST NOT be counted as part of the project.
- **Shared rules.** Changes to these rules are made in the repository that publishes them
  and take effect for every repository at once. A repository MAY document a stricter local
  rule; it MUST NOT document a weaker one without an exception entry.
- **Automation identity.** Scheduled automation commits under a fixed bot identity and a
  workflow-scoped token. A bot account MUST NOT be granted repository administration, and
  MUST NOT push to a branch other than the one its workflow declares.
- **Data ownership.** Every fact a shared file states has exactly one owning repository. A
  shared file MUST NOT transcribe another repository's description, purpose, or status by
  hand; it points at the repository, or it generates the line from the organisation API at
  read time, so it never becomes a second source of truth.

## Exceptions

Each repository SHOULD record its selected profiles and any important deviations in its
contributor guidance or project documentation.

An exception MUST:

1. Identify the requirement being adjusted and the affected scope.
2. Explain why the default does not fit the project.
3. Describe any alternative safeguard or workflow.
4. Be reviewed when the project's purpose or constraints change.

Keep exceptions as narrow as possible. A project-specific decision may add stronger
requirements, and MUST NOT silently weaken an unrelated baseline expectation.

Two adjustments recur often enough to state as rules rather than as exceptions:

- **A generated section inside a tracked file.** A repository MAY generate part of a
  tracked file in place, instead of generating a separate file, only when a consumer reads
  that file at a fixed path and nowhere else. The generator MUST rewrite only the declared
  sections, refuse to write when its input read comes back empty, and be accompanied by a
  workflow step that fails the run when any path outside the declared ones changed.
- **An automated commit on a protected branch.** Automation never pushes the default
  branch directly. It commits on a throwaway branch, opens a pull request, and lets the
  merge write the protected commit. See
  [Organisation Rules](organisation-standards.md#how-an-automated-change-lands).

## The shared file tree

This is the tree a repository in this organisation starts from. Datasets and other large
content belong under a directory of their own, named for the content.

```text
<repository>/
├── .github/
│   └── workflows/            # one file per workflow
├── .gitignore
├── CHANGELOG.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── SECURITY.md
├── docs/                     # optional: prose too long for the README
├── scripts/                  # optional: runnable code the repository owns
└── tests/                    # optional: tests, when they are not beside the code
```

| Entry | Required | Holds | Does not hold |
| --- | --- | --- | --- |
| `README.md` | Always | Purpose, profiles, quick start, usage, validation, links — the index of each. | Anything a contributor needs only when changing the code, and any explanation that a link would carry. |
| `LICENSE` | Always | The unmodified licence text. | A summary, a preamble, or a second licence. |
| `CONTRIBUTING.md` | Always | What is specific to this repository. | The commit shape or the review bar, which the shared rules already fix. |
| `SECURITY.md` | Always | Supported versions, private reporting, what counts as a vulnerability here. | A general essay on security. |
| `CHANGELOG.md` | When the repository publishes releases | Notable changes, newest first. | Commit history, or a per-pull-request log. |
| `.gitignore` | Always | Generated and local artifacts. | Paths that are already tracked. |
| `.github/workflows/` | When the repository has automation | One workflow per file. | Scripts a workflow calls, which belong in `scripts/`. |
| `scripts/` | When the repository owns runnable code | The code, and its tests when they sit beside it. | Vendored third-party code, or a copy of a script another repository owns. |
| `docs/` | When prose outgrows the README | Deep documentation, one topic per file. | Generated output, images, or a second copy of a shared rule. |
| `tests/` | When tests are not beside the code | Test files only. | Fixtures a test can generate at run time. |

### Entries that are not in the tree

| Entry | Why not |
| --- | --- |
| `assets/` | Branding is organisation-wide and lives in the one repository that holds it. A repository references the shared asset. See [Organisation Rules](organisation-standards.md). |
| `CODE_OF_CONDUCT.md`, `CREDITS.md` | A repository that accepts external contributors adds them and says why in its README; the baseline does not require them. |
| `requirements.txt`, `pyproject.toml`, and other manifests | Only when the repository actually resolves dependencies. An empty manifest is a claim about a build that does not exist. |
| Tool-specific folders such as `hf/` or `vendor/` | Only when the repository genuinely integrates that tool. Never scaffolded ahead of the need. |
| `README` in a subdirectory | A directory that needs its own introduction needs splitting, or one line in `docs/`. |

### Principles behind the tree

Four rules explain every placement decision. When a question is not answered explicitly,
one of these is.

1. **One purpose per directory.** A directory a reader cannot describe in one phrase does
   not belong. `scripts/` holds runnable code, `docs/` holds prose, `.github/` holds what
   GitHub itself consumes.
2. **A file at the root is a contract.** Anything at the root is read by a person or a
   tool that will not look in a subdirectory — a contributor, GitHub's security tab, a
   package registry. A file that no such reader looks for belongs in a folder.
3. **Move nothing the ecosystem already fixed.** `README.md`, `LICENSE`, `CONTRIBUTING.md`,
   `SECURITY.md`, `CHANGELOG.md`, and `.gitignore` are recognised by name at the root.
   Renaming one to fit a scheme here would break the tool that reads it.
4. **State a fact once.** A repository that needs a shared rule links to it. It does not
   copy the rule, and it does not restate it in its own words.

### A control-plane repository

A repository whose readers are the organisation's own repositories rather than end users
keeps only the entries it is consumed through:

```text
<control-plane>/
├── .github/
│   └── workflows/
├── .gitignore
├── assets/
├── docs/
├── profile/
└── scripts/
```

Its product-shaped files (`README.md`, `LICENSE`, `CONTRIBUTING.md`, `SECURITY.md`,
`CHANGELOG.md`, `tests/`) are absent on purpose: nobody consumes it as a product, so those
files would restate the shared rules to an audience that reads them elsewhere. `profile/`
holds the organisation profile at the path GitHub reads it from. This shape is an
exception to the tree above and follows [Exceptions](#exceptions).

## The structure of each file

A reader who has opened one repository in this organisation knows where to look inside the
next. Each block below is the order a file presents its content in. A heading that does
not apply is omitted, never emptied.

### `README.md`

```text
# <repository name>                        H1, the name only
<one sentence: what it is, for whom>      tagline, no heading
Profiles: **<profile>**; **<profile>**.   + link to the shared rules
<badges>                                  optional, inside a centred <p>
## <first thing a user does>              quick start, named for the task
## <the data or the interface>            one heading per thing the user reads
## Keeping <thing> current                how the artifact is maintained
## Validation                             the exact command
## Contributing                           link, one line
## License                                link, one line
```

Rules:

- The tagline is one sentence and says what the repository *is*, not how good it is.
- The `Profiles:` line names the profiles from [Profiles](#profiles) and links the shared
  rules. It appears before any badge, so a reader learns the contract before the status.
- Every command in the README is copy-pasteable, and every referenced path exists.
- No section repeats a rule from the shared rules. Link it.

#### The README is an index, not an argument

The root README is the one file a reader opens before they have decided to care. It gets
them to the right place; it does not make the case. Every section above carries the
shortest form that still answers its one question — a table instead of a paragraph about
the table, a command instead of prose about the command, one clause of purpose instead of
three. Rationale, background, and worked examples belong on a `docs/` page, linked from
the section that would otherwise hold them.

- A fact appears once. A sentence that restates a table row, a badge, or a rule is
  deleted, not reworded.
- A section opens with its content, not with an explanation of why the content is shaped
  that way. The tagline at the top is the only place the README says what the repository
  is for.
- A section that needs more than one short paragraph, or more than one screen, is a
  `docs/` page that the README links in a single line.
- The README MUST NOT carry a table of contents, a changelog, a roadmap, a FAQ, or an
  architecture description. Each of those is a `docs/` page, a `CHANGELOG.md`, or an
  issue; a root README that needs one has outgrown the root.

### `CONTRIBUTING.md`

```text
# Contributing
<purpose sentence>  + "Every rule it follows is the shared set in <link>"
## What a <contribution> has to be    bulleted criteria, each stated as a property
## How to contribute                  numbered steps, ending in a pull request
## Working on <the code>              how to change the part that is easy to get wrong
## Commit conventions                 link, or the shape if short
## Code of conduct                    one short paragraph
```

Rules:

- State only what is specific to this repository. The commit body shape, the review bar,
  and the merge method come from the shared rules by link.
- Each criterion in "What a row/entry/change has to be" is a property a reviewer can
  check, not an aspiration.

### `SECURITY.md`

```text
# Security Policy
## Supported versions
## Reporting a vulnerability          where, and what response to expect
## What counts as a vulnerability here   repository-specific, bulleted
## Do not commit secrets              what this repository does hold, and what it does not
```

Rules:

- Name the private channel explicitly (for example **Security → Report a vulnerability**)
  and never invite a public issue for a flaw.
- State a response time in days.

### `CHANGELOG.md`

```text
# Changelog
<format statement>  + link to Keep a Changelog and Semantic Versioning
## [Unreleased]
### Added | Changed | Deprecated | Removed | Fixed | Security
## [X.Y.Z] - YYYY-MM-DD                newest release first
```

Rules:

- Only the headings that have entries appear; an empty `### Fixed` is removed.
- An entry describes what a user gains or loses, in one sentence. Implementation detail
  belongs in the commit.
- `[Unreleased]` never accumulates across a release: its entries move under the new version
  heading when the tag is cut.

### `LICENSE`

- The licence text verbatim, with no added preamble and no summary block.
- The copyright line names the holder once: `Copyright (c) <year> <holder>`.
- A second licence is a second file with a name that states the split; it is never a
  paragraph appended to the first.

### `.gitignore`

- One pattern per line, grouped by what produces it, with a comment naming the producer
  when the pattern is not self-evident.
- Only artifacts that are generated, machine-specific, or secret. A committed file is not
  also ignored.
- No blanket `*` or `!` inversion chains; name the path.

### Workflow YAML — `.github/workflows/<name>.yml`

```text
name: <kebab-case, matches the file>
on:            schedule | workflow_dispatch | push | pull_request
concurrency:   when the job writes anything
permissions:   least privilege, declared explicitly
jobs:
  <id>:
    name: <sentence: what this run accomplishes>
    runs-on: ubuntu-latest
    steps:
      - Check out
      - Set up <runtime>
      - Mint <token>            only when the default token is insufficient
      - <Act>                   the one step that does the work
      - Verify <the runner only touched the declared paths>
      - Commit / report
```

Rules:

- Every `uses:` is pinned to a full commit SHA with the version in a trailing comment. An
  unpinned action fails the run before its log opens.
- A workflow that writes declares `concurrency` and refuses to cancel a run in progress.
- A workflow that writes ends with a step that fails the run when a path outside the ones
  it declares changed.
- Durations, branches, and paths are literals in the file; no value is assembled from the
  event payload into a `run:` string.

### Scripts — `scripts/<name>.py`

```text
#!/usr/bin/env python3
"""One paragraph: what it does, its subcommands or inputs, and its invariant."""

<imports: standard library first, third party second, local third>

<constants: paths and enums, resolved from __file__, never hardcoded absolute>

def <unit>(...):   one function per decision, each with a docstring if not obvious
def main(argv=None) -> int:   argument parsing and dispatch; returns the exit code
if __name__ == "__main__":
    sys.exit(main())
```

Rules:

- `python3 scripts/<name>.py <subcommand>` runs it from the repository root; a path is
  derived from `__file__`, never from the working directory.
- A failure the user must act on exits non-zero with a message naming the file, the value,
  and the allowed values.
- The script is the only writer of the file it maintains. Nothing hand-edits that output,
  and the file the script owns names the script.

### Tests — `scripts/test_<name>.py` or `tests/test_<name>.py`

- Named after the module under test.
- `unittest`: no fixture framework, one class, a `setUp` that builds a throw-away copy in a
  temporary directory and a `tearDown` that removes it.
- One test per behaviour, and the test name states the behaviour as a sentence
  (`test_duplicate_updates_in_place`), not as a method reference.
- Runs as `python3 -m unittest <path>`, which is the exact command CI runs.
- Asserts on the observable output — the written file — not on internal state.

### Docs pages — `docs/<topic>.md`

```text
# <Title>
Status: <adopted | draft>. <one clause of scope>.
Source of truth: <link, or "this document">
Siblings: <link> · <link>            every other page in the same folder, in one line
<intro: what question the page answers, and how it relates to its siblings>
## <topic sections, each answering one question>
```

Rules:

- File names are `kebab-case.md` and name the topic, not the document type.
- A page that restates an upstream source opens with the `Source of truth:` line and names
  what was changed; a page with no upstream counterpart says so.
- The `Siblings:` line is the folder's index. There is no separate index file: a folder of
  rules is navigated from the pages themselves, so adding a page never leaves an index to
  update.
- Cross-links are relative (`repository-standards.md#security-privacy-and-dependencies`),
  so they resolve inside a clone and on GitHub.
- A page states rules. It does not record live values, a roster, a member list, or the
  current state of a setting — those are read from the system that holds them, per
  [Organisation Rules](organisation-standards.md).

## Applying these rules

1. Take the tree for the repository's shape.
2. Add only the optional entries the repository actually needs.
3. Open each file against its block above and reorder or remove what does not apply.
4. If a required entry cannot fit, record the exception per [Exceptions](#exceptions)
   rather than leaving the gap silent.

This baseline is not a mandate to make every repository identical. Select relevant
profiles, document project-specific decisions, and keep any exception narrow and explicit.
