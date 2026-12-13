# PortVerdict Open Dataset — Native PC Ports, ROM SHA-1s & Disc IDs

[![Tracked Repos](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.summary.tracked_repos_label&label=Audited%20PC%20Ports&color=f26440&style=flat-square)](https://portverdict.com/all-versions/)
[![Verified ROM SHA-1s](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.summary.rom_hashes_label&label=ROM%20Checksums&color=6bc492&style=flat-square)](https://portverdict.com/tools/rom-sha1-checker/)
[![Verified Disc IDs](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.summary.disc_ids_label&label=Console%20Disc%20IDs&color=6bc492&style=flat-square)](https://portverdict.com/tools/console-disc-id-checker/)
[![Last Verified](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.summary.checked_iso&label=Last%20Patrol&color=3d3c37&style=flat-square)](https://portverdict.com/new-ports/)
[![License: CC0-1.0](https://img.shields.io/badge/data-CC0%201.0-lightgrey?style=flat-square)](./LICENSE)

Machine-readable, clean-room public metadata powering **[PortVerdict](https://portverdict.com/)** — an independent compatibility directory and 100% client-side verification lab for open-source native PC ports, decompilations, and static recompilations across N64, GameCube, Wii, Wii U, Xbox 360, PS2, Nintendo DS, SNES, Genesis, and Classic PC engines.

> **Strict Clean-Room & Zero-Piracy Charter**
> - **Zero ROMs, zero disc ISOs, zero console BIOS files, zero decryption keys, and zero direct binary mirrors.**
> - **Factual public forge metadata only** (GitHub GraphQL & GitLab REST tags, archive status, SPDX/root licenses, and upstream-audited checksum constants). No verbatim release-note copying and no scraped non-commercial wikis.
> - Active-console DMCA §1201 quarantine projects are strictly excluded.

---

## Included Datasets (`CC0-1.0`)

| File | Records | Refresh Cadence | Description |
| :--- | :---: | :---: | :--- |
| [`data/patrol-summary.json`](./data/patrol-summary.json) | **174 repos** | Automated every 6h via GitHub Actions | Live release tags, archive/prerelease flags, SPDX/audited licenses, official forge URLs, and Shields.io `by_slug` lookup map. |
| [`data/rom-hashes.json`](./data/rom-hashes.json) | **88 SHA-1s** | Audited on upstream changes | Source-verified 40-hex canonical ROM `SHA-1` constants (`supportedHashes.json`, `Extract.cpp`, `config.yml` + No-Intro) with accepted/rejected port rules. |
| [`data/console-disc-ids.json`](./data/console-disc-ids.json) | **48 IDs** | Audited on upstream changes | GameCube, Wii, PS2, and Xbox 360 retail Disc IDs & Title IDs mapped to verified clean-room native PC ports. |

---

## Free Offline Browser Tools (0 Bytes Uploaded)

Because AI assistants and static tables cannot read or hash your local retail dumps, PortVerdict provides six 100% offline WebCrypto tools that run strictly in browser RAM:

- **[Universal ROM SHA-1 Checker](https://portverdict.com/tools/rom-sha1-checker/)** — verify retail cartridge checksums offline across N64, SNES, and Genesis ports.
- **[N64 Format Checker & Offline `.v64`/`.n64 → .z64` Swapper](https://portverdict.com/tools/n64-rom-format-checker/)** — decode 64-byte N64 cartridge headers, detect fake renamed extensions, and byte-swap to canonical Big-Endian `.z64` in local browser RAM.
- **[Console Disc ID & Xbox 360 Title ID Checker](https://portverdict.com/tools/console-disc-id-checker/)** — reads only the first 64 KB header slice (plus sparse XGD2/XGD3 offsets) to identify GameCube, Wii, RVZ, PS2, and Xbox 360 dumps offline.
- **[Ship of Harkinian ROM Checker](https://portverdict.com/tools/ship-of-harkinian-rom-checker/)** — check all 23 Ocarina of Time accepted & rejected dumps (`oot.o2r` / `oot-mq.o2r`).
- **[Majora's Mask ROM Checker](https://portverdict.com/tools/majoras-mask-rom-checker/)** — side-by-side compatibility verdict for *Zelda 64: Recompiled* vs *2 Ship 2 Harkinian*.
- **[PC Port Official Repo & Scam Verifier](https://portverdict.com/tools/port-safety-verifier/)** — check any URL or repository name offline against all 174 audited official repositories and known ClickFix / fake-recomp red flags.

---

## Live Shields.io Badges for Maintainers & Awesome Lists

Any repository README or community directory can embed live, zero-maintenance version badges backed directly by [`data/patrol-summary.json`](./data/patrol-summary.json):

### Example: Live Port Status Badge (Ship of Harkinian)
[![Ship of Harkinian](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.by_slug%5B%22HarbourMasters%2FShipwright%22%5D.badge&label=Ship%20of%20Harkinian&color=6bc492&style=flat-square)](https://portverdict.com/ocarina-of-time-pc-port/)

```markdown
[![Ship of Harkinian](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fczdtech%2Fportverdict-data%2Fmain%2Fdata%2Fpatrol-summary.json&query=%24.by_slug%5B%22HarbourMasters%2FShipwright%22%5D.badge&label=Ship%20of%20Harkinian&color=6bc492&style=flat-square)](https://portverdict.com/ocarina-of-time-pc-port/)
```

Replace `HarbourMasters%2FShipwright` with any URL-encoded repository slug present in `by_slug` (for example `Zelda64Recomp%2FZelda64Recomp`, `hedge-dev%2FUnleashedRecomp`, `OpenRCT2%2FOpenRCT2`, `LostArtefacts%2FTRX`, or `TwilitRealm%2Fdusklight`).

---

## Corrections & Maintainer Submissions

Spot a renamed repository, updated license, new matching decompilation, or corrected checksum?
- Open an issue in this repository, or
- Email `contact@portverdict.com` (see [PortVerdict Contact & Audit Criteria](https://portverdict.com/contact/) and [Editorial Methodology](https://portverdict.com/about/)).
- Follow weekly factual release digests via **[RSS (`/rss.xml`)](https://portverdict.com/rss.xml)** or the **[New PC Ports Radar](https://portverdict.com/new-ports/)**.
