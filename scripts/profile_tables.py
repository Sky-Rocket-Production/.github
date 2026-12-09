#!/usr/bin/env python3
"""Generate the Products and Team sections of profile/README.md.

The organisation page is rendered from this file. Both sections list live membership
rather than a hand-kept copy: the Products table is one row per repository in the
organisation, the Team table one row per member. Nobody edits either by hand, and a
run rewrites both from the organisation itself, so the page cannot drift from its
source.

Reading the organisation is also the safety check. `regenerate` refuses to write when
the repository list or the member list comes back empty, because an empty response
means the token could not read the organisation, not that the organisation is empty.
A failed read therefore fails the run instead of replacing a correct page with empty
tables.

Subcommands:

    check   regenerate into a temporary copy, fail if README.md would change
    write   regenerate in place
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_ORG = "Sky-Rocket-Production"
DEFAULT_PROFILE = Path(__file__).resolve().parents[1] / "profile" / "README.md"

MAINTAINER_LABEL = "👨‍💻 Founder / Maintainer"
DEFAULT_ROLE = "Member"

# Team slug -> role label, checked in order. A member in none of these teams is a Member.
ROLES = {"maintainers": MAINTAINER_LABEL}

PRODUCTS_HEADING = "## Products"
TEAM_HEADING = "## Team"


def _next_link(header: str) -> str:
    for part in header.split(","):
        section = part.split(";")
        if len(section) == 2 and section[1].strip() == 'rel="next"':
            return section[0].strip().strip("<>")
    return ""


def api(path: str) -> list[dict]:
    """GET a paginated GitHub collection and return every page flattened."""
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN is not set")

    items: list[dict] = []
    url = f"https://api.github.com{path}"
    while url:
        request = urllib.request.Request(
            url,
            headers={
                "Accept": "application/vnd.github+json",
                "Authorization": f"Bearer {token}",
                "X-GitHub-Api-Version": "2022-11-28",
            },
        )
        try:
            with urllib.request.urlopen(request) as response:
                items.extend(json.loads(response.read().decode("utf-8")))
                url = _next_link(response.headers.get("Link") or "")
        except urllib.error.HTTPError as error:
            raise SystemExit(f"GET {url} failed: {error.code} {error.reason}") from error
    return items


def collect_products(org: str) -> list[dict[str, str]]:
    """One row per repository in the organisation, sorted by name.

    An empty list is treated by `regenerate` as an unreadable organisation rather
    than an empty one, so nothing is written on a failed read.
    """
    repos = {repo["name"]: repo for repo in api(f"/orgs/{org}/repos?per_page=100")}

    rows: list[dict[str, str]] = []
    for name in sorted(repos):
        repo = repos[name]
        rows.append(
            {
                "name": name,
                "org": org,
                "description": repo.get("description") or "No description yet.",
                "status": "Archived" if repo.get("archived") else "Active",
            }
        )
    return rows


def api_or_none(path: str) -> list[dict] | None:
    """Read a collection, returning None when the token may not see it.

    The token a workflow gets by default can read an organisation's repositories
    and members but not its teams, and that permission cannot be granted on a free
    plan. A role is a nicety, so a refusal here falls back to a coarser source
    instead of failing the run and leaving the page stale.
    """
    try:
        return api(path)
    except SystemExit as error:
        print(f"warning: {error}", file=sys.stderr)
        return None


def _roles_from_teams(org: str) -> dict[str, str] | None:
    """Login -> role label from the role teams, or None if teams are unreadable."""
    roles: dict[str, str] = {}
    for slug, label in ROLES.items():
        members = api_or_none(f"/orgs/{org}/teams/{slug}/members?per_page=100")
        if members is None:
            return None
        for member in members:
            roles[member["login"]] = label
    return roles


def _roles_from_ownership(org: str) -> dict[str, str]:
    """Login -> role label from organisation ownership, which needs no extra scope."""
    owners = api(f"/orgs/{org}/members?role=admin&per_page=100")
    return {member["login"]: MAINTAINER_LABEL for member in owners}


def existing_roles(readme: str) -> dict[str, str]:
    """Login -> role as the Team table currently spells it."""
    roles: dict[str, str] = {}
    for line in readme.splitlines():
        cells = [cell.strip() for cell in line.split("|")[1:-1]]
        if len(cells) != 2:
            continue
        match = re.fullmatch(r"\[([^\]]+)\]\(https://github\.com/[^)]+\)", cells[1])
        if match:
            roles[match.group(1)] = cells[0]
    return roles


def collect_team(org: str, previous: dict[str, str] | None = None) -> list[dict[str, str]]:
    """One row per member, carrying the role their team or ownership gives them.

    Sorted by role first so the maintainer reads at the top, then by login, so a run
    that changes nothing produces an identical table. An empty member list is
    rejected by `regenerate`, because it means the membership read failed.

    Teams are the authority, but the token a workflow gets by default is refused by
    the team endpoints and that permission cannot be granted on a free plan. Roles
    therefore fall back to organisation ownership and then to roles already present
    in the profile.
    """
    members = api(f"/orgs/{org}/members?per_page=100")
    previous = previous or {}

    roles = _roles_from_teams(org)
    if roles is None:
        roles = {**previous, **_roles_from_ownership(org)}

    rows = [
        {
            "login": member["login"],
            "role": roles.get(member["login"]) or previous.get(member["login"], DEFAULT_ROLE),
        }
        for member in members
    ]
    return sorted(rows, key=lambda row: (row["role"] != MAINTAINER_LABEL, row["login"].lower()))


def _cell(text: str) -> str:
    """Make a value safe inside a Markdown table cell."""
    return " ".join(text.split()).replace("|", "\\|")


def render_products(products: list[dict[str, str]]) -> str:
    lines = [
        PRODUCTS_HEADING,
        "",
        "| Project | Description | Status |",
        "|---------|-------------|--------|",
    ]
    for product in products:
        name = product["name"]
        lines.append(
            f"| [{name}](https://github.com/{product['org']}/{name}) "
            f"| {_cell(product['description'])} "
            f"| {product['status']} |"
        )
    return "\n".join(lines)


def render_team(team: list[dict[str, str]]) -> str:
    lines = [
        TEAM_HEADING,
        "",
        "| Role | Member |",
        "|------|--------|",
    ]
    for member in team:
        login = member["login"]
        lines.append(f"| {_cell(member['role'])} | [{login}](https://github.com/{login}) |")
    return "\n".join(lines)


def _replace_section(text: str, heading: str, replacement: str) -> str:
    """Replace a `## ` section body, keeping its trailing separator intact."""
    start = text.find(heading)
    if start == -1:
        raise SystemExit(f"profile/README.md has no '{heading}' heading")

    end = text.find("\n## ", start + len(heading))
    if end == -1:
        return text[:start] + replacement + "\n"

    # The section body ends at the `---` that closes it, not at the next heading.
    # Keep that separator so the document's structure survives the rewrite.
    separator = text.rfind("\n---", start, end)
    tail = text[separator:] if separator != -1 else text[end:]
    return text[:start] + replacement + "\n" + tail


def regenerate(readme: str, org: str) -> str:
    products = collect_products(org)
    team = collect_team(org, existing_roles(readme))

    # An empty product list means the token could not read the organisation, not
    # that the organisation is empty. Writing that out would replace a correct page
    # with sections nobody verified, so stop instead and leave the file alone.
    if not products:
        raise SystemExit(f"{org} returned no repositories to list")

    # An empty result can mean the token cannot read membership. Never publish it as
    # a successful refresh.
    if not team:
        raise SystemExit(
            f"{org} returned no readable members; refusing to publish an empty team table"
        )

    text = _replace_section(readme, PRODUCTS_HEADING, render_products(products))
    return _replace_section(text, TEAM_HEADING, render_team(team))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Refresh the profile sections")
    parser.add_argument("command", choices=("check", "write"))
    parser.add_argument("--org", default=os.environ.get("SRP_ORG", DEFAULT_ORG))
    parser.add_argument("--profile", type=Path, default=DEFAULT_PROFILE)
    args = parser.parse_args(argv)

    current = args.profile.read_text(encoding="utf-8") if args.profile.exists() else ""
    expected = regenerate(current, args.org)

    if args.command == "check":
        if current != expected:
            print("profile/README.md is out of date; run `python3 scripts/profile_tables.py write`")
            return 1
        print("profile/README.md sections are current")
        return 0

    args.profile.parent.mkdir(parents=True, exist_ok=True)
    args.profile.write_text(expected, encoding="utf-8")
    print(f"wrote {args.profile}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
