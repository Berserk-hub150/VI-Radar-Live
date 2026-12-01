# VI Radar — Live edition

Independent GTA VI community tracker. Public repository metadata, historic technical benchmarks, and published legal notices. No project code or game downloads are collected or linked.

## Deploy (free on a public GitHub repository)
1. The source files are already on the default branch.
2. In Settings → Pages, select **GitHub Actions** as the source.
3. In Actions → Update and publish VI Radar, choose **Run workflow**. Allow Actions and write access if your repository settings or branch rules prevent the snapshot commit.
4. Open the Pages URL shown in the deployment. The GitHub star button points to this repository.

The workflow collects at minute 17 and 47 each hour, commits the JSON history and explicitly deploys Pages. GitHub can delay scheduled jobs. No personal token or always-on PC required. The browser checks the published JSON every minute; the Refresh view button only reloads that JSON, not the upstream APIs.

## Scope
- Search GitHub's public repository metadata (four queries, up to 100 results per query, minimum five stars); check previously seen IDs even when they drop out of search.
- Preserve last-known counts and bounded star history. HTTP 404 is *unavailable*, not proof of a ban; HTTP 451 is a legal restriction. Failed checks are marked unknown. Search is not exhaustive.
- Check the current and previous two months of GitHub's public DMCA archive for relevant named notices, with a GTA VI text filter. Only links to notices, never removed source mirrors. New notice counts remain unknown pending editorial review. The initial benchmark and two archive entries are the inherited historical snapshot, not independently verified by the updater.
- API failures are reported in the JSON and UI. Rankings by GitHub stars are separate from manually sourced technical benchmark scores. No automated measurement of FPS, no fabricated scores.

## Local testing
`python3 -m http.server 8000` then open `http://localhost:8000`. `python3 scripts/update.py` collects metadata when Internet is available; optionally set `GITHUB_TOKEN` for higher API limits. Run `python3 -m unittest discover -s scripts` for offline collector tests.
