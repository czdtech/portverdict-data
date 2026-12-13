#!/usr/bin/env python3
"""Refresh data/patrol-summary.json using official GitHub GraphQL and GitLab REST APIs.

Strictly collects factual public repository metadata only (release tag, publication date,
archive flag, prerelease status, and push date). Zero ROMs, zero binaries, zero release prose.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "patrol-summary.json"
HASHES_PATH = ROOT / "data" / "rom-hashes.json"
DISCS_PATH = ROOT / "data" / "console-disc-ids.json"

IGNORE_TAG_SLUGS = {
    "MorsGames/sm64plus",
    "N64Recomp/N64Recomp",
    "snesrev/zelda3",
    "zeldaret/tp",
    "zeldaret/tww",
    "zeldaret/oot",
    "n64decomp/mk64",
    "pmret/papermario",
    "hedge-dev/XenonRecomp",
    "hedge-dev/XenosRecomp",
    "rexglue/rexglue-sdk",
    "mzzvxm/LARecomp",
    "ioquake/ioq3",
    "yquake2/yquake2",
    "OpenXcom/OpenXcom",
    "XProger/OpenLara",
    "JACoders/OpenJK",
    "pelya/openttd-android",
    "alanwoolley/CorsixTH-Android",
    "SlaveOfIDO/blastcorps",
    "Mr-Wiseguy/banjo-tooie",
    "ran-j/PS2Recomp",
    "KIexster/god-of-war-recomp",
    "tangosdev/sm64ds-decomp",
    "tangosdev/sm64ds-pc-port",
    "SCOPIC64/sm64ds-coop-port",
    "chasem-dev/sms-pc-port",
    "chasem-dev/sms-android",
    "chasem-dev/sms-english",
    "doldecomp/sms",
    "n64decomp/perfect_dark",
    "gitlab.com/dk64_decomp/dk64",
    "doldecomp/melee",
    "ACreTeam/ac-decomp",
    "SMGCommunity/Petari",
    "encounter/aurora",
    "ExpansionPak/DolRecomp",
    "ZeldaWWHDDecomp/wwhd",
}

UA = "portverdict-data-bot/1.0 (+https://portverdict.com/about/)"


def graphql_batch(slugs: list[str], token: str) -> dict[str, dict]:
    fragments = []
    alias_to_slug: dict[str, str] = {}
    for idx, slug in enumerate(slugs):
        owner, name = slug.split("/", 1)
        alias = f"r{idx}"
        alias_to_slug[alias] = slug
        fragments.append(
            f'{alias}: repository(owner: {json.dumps(owner)}, name: {json.dumps(name)}) {{ '
            "isArchived pushedAt "
            "latestRelease { tagName publishedAt isPrerelease } "
            "releases(first: 1, orderBy: {field: CREATED_AT, direction: DESC}) { "
            "nodes { tagName publishedAt isPrerelease } } }"
        )
    query = "query { " + " ".join(fragments) + " }"
    payload = json.dumps({"query": query}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": UA,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    data = raw.get("data") or {}
    out: dict[str, dict] = {}
    for alias, slug in alias_to_slug.items():
        node = data.get(alias)
        if not isinstance(node, dict):
            continue
        rel = node.get("latestRelease")
        if not rel:
            nodes = (node.get("releases") or {}).get("nodes") or []
            rel = nodes[0] if nodes else None
        out[slug] = {
            "archived": bool(node.get("isArchived", False)),
            "pushed_at": (node.get("pushedAt") or "")[:10],
            "latest_tag": (rel or {}).get("tagName") or "",
            "published_at": ((rel or {}).get("publishedAt") or "")[:10],
            "prerelease": bool((rel or {}).get("isPrerelease", False)),
        }
    return out


def fetch_gitlab(slug: str) -> dict | None:
    proj = slug.removeprefix("gitlab.com/")
    enc = urllib.parse.quote(proj, safe="")
    req = urllib.request.Request(
        f"https://gitlab.com/api/v4/projects/{enc}",
        headers={"User-Agent": UA},
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            info = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError:
        return None
    latest_tag = ""
    published_at = ""
    try:
        r_req = urllib.request.Request(
            f"https://gitlab.com/api/v4/projects/{enc}/releases?per_page=1",
            headers={"User-Agent": UA},
        )
        with urllib.request.urlopen(r_req, timeout=15) as r_resp:
            rels = json.loads(r_resp.read().decode("utf-8"))
            if isinstance(rels, list) and rels:
                latest_tag = rels[0].get("tag_name") or ""
                published_at = (rels[0].get("released_at") or rels[0].get("created_at") or "")[:10]
    except urllib.error.URLError:
        pass
    return {
        "archived": bool(info.get("archived", False)),
        "pushed_at": (info.get("last_activity_at") or "")[:10],
        "latest_tag": latest_tag,
        "published_at": published_at,
        "prerelease": False,
    }


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN") or ""
    if not token:
        print("Error: GITHUB_TOKEN is required for GitHub GraphQL API.", file=sys.stderr)
        return 1

    doc = json.loads(DATA_PATH.read_text("utf-8"))
    repos = doc.get("repos") or []
    gh_slugs = [r["slug"] for r in repos if not r["slug"].startswith("gitlab.com/")]
    gl_slugs = [r["slug"] for r in repos if r["slug"].startswith("gitlab.com/")]

    fetched: dict[str, dict] = {}
    for i in range(0, len(gh_slugs), 25):
        batch = gh_slugs[i : i + 25]
        try:
            fetched.update(graphql_batch(batch, token))
        except Exception as exc:  # noqa: BLE001
            print(f"Warning: GitHub batch {i} failed: {exc}", file=sys.stderr)

    for slug in gl_slugs:
        info = fetch_gitlab(slug)
        if info:
            fetched[slug] = info

    failed = len(repos) - len(fetched)
    failure_rate = failed / max(len(repos), 1)
    print(f"Fetched {len(fetched)}/{len(repos)} repos (failed={failed}, rate={failure_rate:.1%})")
    if failure_rate > 0.15:
        print("Circuit breaker triggered (>15% fetch failures); aborting write.", file=sys.stderr)
        return 2

    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today_iso = now_utc[:10]
    active_cnt = 0
    pre_cnt = 0
    arch_cnt = 0
    changed = False
    new_by_slug = {}

    for item in repos:
        slug = item["slug"]
        live = fetched.get(slug)
        if live:
            archived = live["archived"]
            prerelease = live["prerelease"]
            if not archived and not prerelease and item.get("prerelease") and slug in IGNORE_TAG_SLUGS:
                prerelease = True
            new_tag = item["latest_tag"]
            if slug not in IGNORE_TAG_SLUGS and live["latest_tag"]:
                new_tag = live["latest_tag"]
            new_pub = live["published_at"] or item.get("published_at", "")
            new_push = live["pushed_at"] or item.get("pushed_at", "")
            if (
                new_tag != item["latest_tag"]
                or archived != item["archived"]
                or new_pub != item.get("published_at", "")
            ):
                changed = True
            item["archived"] = archived
            item["prerelease"] = prerelease
            item["latest_tag"] = new_tag
            item["published_at"] = new_pub
            item["pushed_at"] = new_push

        if item["archived"]:
            item["status"] = "archived"
            arch_cnt += 1
        elif item["prerelease"]:
            item["status"] = "prerelease"
            pre_cnt += 1
        else:
            item["status"] = "active"
            active_cnt += 1

        tag = item["latest_tag"] or "source"
        item["badge"] = f"{tag} ({item['status']})" if item["status"] != "active" else tag
        new_by_slug[slug] = {
            "name": item["name"],
            "status": item["status"],
            "latest_tag": tag,
            "badge": item["badge"],
            "published_at": item.get("published_at", ""),
            "license": item.get("license", ""),
            "verdict_url": item.get("verdict_url", "https://portverdict.com/"),
        }

    # Also update checked_iso once per UTC calendar day or when any repo metadata changed
    if not changed and doc.get("checked_iso") == today_iso:
        print("No tag/status changes and already checked today; skipping file write.")
        return 0

    hashes_count = len(json.loads(HASHES_PATH.read_text("utf-8")).get("hashes", []))
    discs_count = len(json.loads(DISCS_PATH.read_text("utf-8")).get("disc_ids", []))

    doc["checked_iso"] = today_iso
    doc["checked_utc"] = now_utc
    doc["summary"] = {
        "total_repos": len(repos),
        "active": active_cnt,
        "prerelease": pre_cnt,
        "archived": arch_cnt,
        "rom_hashes": hashes_count,
        "disc_ids": discs_count,
        "tracked_repos_label": f"{len(repos)} audited",
        "rom_hashes_label": f"{hashes_count} SHA-1s",
        "disc_ids_label": f"{discs_count} IDs",
        "checked_iso": today_iso,
    }
    doc["by_slug"] = new_by_slug
    DATA_PATH.write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", "utf-8")
    print(f"Updated {DATA_PATH} (checked_iso={today_iso}, active={active_cnt}, pre={pre_cnt}, arch={arch_cnt})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
