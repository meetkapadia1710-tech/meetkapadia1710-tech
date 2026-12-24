# Maintaining the profile

The README is the public profile. The Python validator and GitHub Actions workflows
maintain the SVGs served from the `output` branch. Python 3.9 or newer is
required, plus the packages in `scripts/requirements-art.txt`.

## Theme

The profile is a Latverian banknote: Doom rules a country, so his face is on the money.
Dark mode prints it on deep green stock and light mode on banknote paper. Every color
lives in `DARK` and `LIGHT` in `scripts/note_art.py`. The tech rows, `snake.yml`, and the
LeetCode card in `README.md` repeat those values, so change them together.

- `scripts/note_art.py` draws the shared line work: lathe rosettes, braids, and waves.
  Each project's seal is generated from its slug, so no two match.
- `scripts/mask_portrait.py` engraves the mask. Parallel lines cross a height field, which
  bends them and sets their thickness.
- `scripts/generate_hero.py` prints the desktop and mobile headers, the tagline, link
  buttons, and navigation. Brand icons come from `data/brand_icons.json` (Simple Icons, CC0).
- `scripts/generate_profile_art.py` prints the headings, project cards, ledgers, divider,
  and footer. Project copy lives in `data/projects.json`. The AI/ML and Achievements
  ledgers read their text tables in `README.md`.
- `scripts/generate_tech_icons.mjs` prints the technology stamps from the pinned CC0
  Simple Icons package. Java and VS Code use monograms.
- `scripts/generate_proof.py` prints the stats strip. `data/proof.json` holds fallback
  values for when LeetCode or CodeChef cannot be read. The strip is published to `output`,
  not committed.
- `scripts/outlined_type.py` turns text into shapes using the OFL fonts in `assets/fonts`,
  because GitHub does not load web fonts inside SVGs. `scripts/outline_cards.py` does the
  same for the live cards, and `--light` also writes their light versions.
- Headers, ledgers, technology stamps, and the stats strip have `-mobile` versions, which
  `README.md` selects below 600 px so their text stays readable on phones.
- The rosettes, eyes, and taglines are the only animated parts, and they respect
  reduced-motion preferences.
- `assets/social-preview.png` is a static 1280×640 export of the dark header for GitHub's
  social preview setting. Export it again after changing the header.
- Last Signal reports the latest public push for the profile owner, excluding the profile
  repository. `scripts/generate_last_signal.py` runs in the daily countdown workflow using
  its built-in token. A failed request leaves the previous SVG on `output`.
- `.github/workflows/snake.yml` sets the stats, languages, and snake colors. The
  stats card hides rank and stars. `scripts/set_snake_background.py` adds a panel in
  each theme's color and reduced-motion support to both snake SVGs.
- The `CARD_DATES` constant in `scripts/generate_doomsday_countdown.py` holds the
  [U.S. theatrical release](https://movies.disney.com/avengers-doomsday) and
  internship switch dates. The card counts down by UTC calendar day, shows
  “NOW IN THEATERS” from December 18 through December 31, 2026, and shows
  “OPEN TO SDE & FULL-STACK INTERNSHIPS” from January 1, 2027 onward.
  `assets/doomsday-countdown.svg` is the committed preview.
  Update Doomsday Countdown publishes `doomsday-countdown.svg` to `output` daily
  at 00:11 UTC. The full card workflow also generates the countdown so it stays
  in the output bundle during a full publish.

To regenerate the committed preview:

```sh
python scripts/generate_doomsday_countdown.py --output assets/doomsday-countdown.svg
```

## Content refresh checklist

- Open both portfolio links and confirm the header and Connect targets match.
- Verify each source link against the GitHub API and link only public repositories.
- Confirm Current Focus entries with the owner before removing or replacing them.
- Check the live LeetCode solved count and CodeChef rating before updating the
  README. Keep existing values when the live number cannot be verified.
- Update the README review date after these checks.

## Local checks

From the repository root, run:

```sh
npm ci --ignore-scripts --no-audit --no-fund
python -m pip install -r scripts/requirements-art.txt
python scripts/generate_hero.py
python scripts/generate_profile_art.py
node scripts/generate_tech_icons.mjs
git add --intent-to-add -- assets
git diff --exit-code -- assets
python -m unittest discover -s tests -v
python scripts/validate_profile_assets.py dist
python scripts/validate_profile_assets.py dist --asset doomsday-countdown.svg
python scripts/validate_profile_assets.py dist --asset last-signal.svg
```

The validation commands require generated SVGs in `dist/`. Validation exits with status 1 if
an expected asset is missing, empty, malformed, an error card, or lacks basic
renderable content. The tests create their own temporary assets.

Run `actionlint` to check all workflow files. CI uses actionlint 1.7.7 and verifies
the downloaded release against a fixed SHA-256 checksum. When updating that
version, update its checksum in `.github/workflows/ci.yml` as well.

## Generation and publication

`Generate Profile Cards` runs at 00:17 and 12:17 UTC (05:47 and 17:47 IST), on
selected pushes to `main`, or manually from the repository's Actions tab.
Scheduled execution times may be delayed by GitHub.

The generation job has read-only repository access. It runs tests, generates every
card, validates them, and uploads a short-lived artifact. A separate job
downloads that artifact and publishes it to `output` with write permission.
Only runs from `main` can publish; manual runs from other branches generate an
artifact for inspection. A failure before publication leaves existing cards intact.

The activity graph is generated directly from GitHub's contribution calendar API
with the automatic read-only `GITHUB_TOKEN`. It displays the last 31 UTC dates and
does not depend on an external graph-rendering service. Missing or incomplete API
data stops publication rather than replacing the existing graph with false zeroes.
For local generation, set `GITHUB_TOKEN` in your environment and run:

```sh
python scripts/generate_activity_graph.py meetkapadia1710-tech
```

After adding a new generated image, push the changes to `main` and let the
generation workflow finish successfully. The new `output` URL will not exist
until the first successful publication.

### Automatic activity updates

`Update Contribution Activity` refreshes the graph after every push to this
repository's `main` branch, regardless of which files changed. It also runs every
15 minutes, at minutes 7, 22, 37, and 52 UTC, so contributions from your other
repositories appear automatically once GitHub's contribution calendar records them.
You do not need to edit the README or regenerate the image manually.

GitHub can delay scheduled runs, contribution processing, and image-cache refreshes,
so a commit may take longer than 15 minutes to appear. Local commits must be pushed
to GitHub and qualify for the contribution calendar before they can appear.

This lightweight workflow generates and validates only the dark and light activity graphs.
Publication preserves the other files in `output`, and the publishing workflows
share a concurrency group to prevent concurrent writes. Read-only generation and
write access restricted to publication also apply to these refreshes. API failures
leave the previous graph intact. The full card workflow continues its existing
twice-daily schedule.

Manual runs are available in the Actions tab. An optional `repository_dispatch`
event named `contribution-activity` can also request an update from another
repository or integration, but the 15-minute schedule requires no such setup.

The stats and language actions explicitly use `core_version: ""`, which selects
the bundled core dependency installed from the pinned action's frozen lockfile.
Do not remove that override: the action's default `v2` downloads a mutable npm tag.
Review the bundled version and lockfile when upgrading the action.

`Validate Profile Repository` runs tests and workflow linting on pull requests,
including Dependabot updates, and pushes to `main`. It has read-only access and
does not generate or publish cards. To enforce these checks before merging, make
its `validate` job a required status check in the repository's branch protection
or ruleset settings.

## Troubleshooting

### Header view counter

The profile header uses [Hits](https://github.com/silentsoft/hits) for its live view counter.
The former Komarev badge failed through GitHub's image proxy even when some direct
requests succeeded. On 2026-10-14, its last readable total was 200; `extraCount=200`
carries that total into the replacement counter. Keep this offset fixed, and keep
the `github.com/meetkapadia1710-tech` counter path unchanged to retain future counts.
Click the badge to open its statistics page.

This badge counts image requests, not unique visitors. GitHub's image caching can
delay updates. Keep it as a live external image: downloading it in the scheduled
card workflow would count workflow requests instead of profile views.

### Generated cards

1. Open the failed Actions run and inspect the first failing step. Generation
   failures can involve API limits, credentials, or upstream dependency changes.
2. For validation failures, inspect the generated SVG and reproduce the issue
   with a regression test before changing the validator. Fix the generator or
   its options if it emitted an error card.
3. For publication failures, check permissions and rules affecting `output`.
   The publishing job uses the repository's automatic `GITHUB_TOKEN`; no personal
   access token is configured.
4. Rerun the workflow from `main` after resolving the issue. Inspect the updated
   images in the profile.

The SVG check is a structural safeguard, not a full browser renderer. It handles
basic geometry, text, inline display/visibility, and local `<use>` references.
It does not evaluate stylesheets, clipping, external images, or animations;
animated cards may intentionally begin transparent. Visually inspect cards when
changing generators or themes. Other badges and images loaded directly from
external services in the README are outside this publication check.
