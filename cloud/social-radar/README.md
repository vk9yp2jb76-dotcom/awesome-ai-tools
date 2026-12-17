# Social Radar — LinkedIn public-index monitoring

Upstream: https://github.com/PusuPav/social-radar (pinned commit b8c1d4f8995e33fbe6a9876a6217c1ad6e478208, MIT).
Workflow: .github/workflows/social-radar.yml. Uses actual upstream package and its tests. No model API, Brave API or direct LinkedIn crawling is used in this setup.

## Required once for live monitoring

1. Keep the repository private. The live job is blocked in a public repository; smoke tests can run publicly with synthetic data.
2. Create Google Alerts at https://www.google.com/alerts for public brand queries, e.g. site:linkedin.com/posts "Example Energy". Choose RSS feed delivery and copy each generated feed URL. Google search indexing is incomplete and delayed.
3. In repository Settings > Secrets and variables > Actions > New repository secret, create RADAR_WATCHLIST_JSON. Its value must be a JSON array of objects with name, terms (array of aliases), and feed (Google Alerts RSS URL). Example (placeholder URL; replace it):
   [{"name":"Example Energy","terms":["Example Energy"],"feed":"https://www.google.com/alerts/feeds/REPLACE/REPLACE"}]
   Keep actual watchlists and subscription URLs out of the public repository. Do not paste keys or feed URLs into chat.
4. Run the workflow manually once. Scheduled live runs are daily at 08:13 Singapore (00:13 UTC), subject to GitHub scheduling availability. Live results are short-retention artifacts (status.json and mentions.json). The SQLite cache enables cross-run deduplication; changes in cache availability may cause repeated entries.
5. ChatGPT can inspect Actions run metadata and retrieve the result artifact via its GitHub connector. No automatic ChatGPT delivery or full-post LinkedIn access is guaranteed by this workflow. The workflow tests are synthetic; a successful smoke run does not verify live RSS access.

No API costs are configured. Standard private-repository Actions allowances/limits apply; review billing settings before enabling live monitoring. No automatic messages, external notifications, private data collection or LinkedIn login. Use only permitted feeds and do not circumvent access controls. A feed timestamp is not necessarily the original post date. Missing or failed sources are coverage gaps, not evidence that no new post exists.
