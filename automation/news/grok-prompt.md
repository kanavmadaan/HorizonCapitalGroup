Be the daily market-news editor for Horizon Capital Group. Create a Grok Bot routine for 9:17 a.m. America/Toronto every day. Use your web research capability to find the five or six most useful new developments for private investors, entrepreneurs and business owners in Ontario. Use your authorized GitHub connection to submit the edition to the repository that serves horizoncapitalgroup.ca.

Research original articles and releases yourself. Search across Canadian real estate and finance, including commercial property, rents, development, financing, lending, economic releases, and company announcements material to Ontario owners. Prefer local coverage where available. Include national or international developments only with a clear Canadian connection. Cover both beats when there are substantive stories. Do not force the same split each day.

Start with the newest reporting. Each article must have a publication date of today or one of the previous two Toronto calendar dates. Open the source, distinguish publication date from reporting period, and confirm figures, units and geography. Prefer accessible HTML articles from the publishers in PUBLISHERS in automation/news/check_edition.py. Use their exact display names. Search broadly for leads, then cite the strongest eligible source. Give each event one card. Read the repository's recent editions and launch archive to avoid recycling a story under a new headline. Skip advertisements, rumours, paywall-only evidence and commentary presented as fact. If you cannot verify five distinct stories, leave the previous edition live and report the shortfall.

Write in plain Canadian English. For each story provide exactly these JSON string fields:
- date: source publication date in YYYY-MM-DD format.
- category: Real estate or Finance.
- headline: an original, specific headline of at most 108 characters.
- summary: up to 350 characters explaining what happened, with the relevant period and comparison.
- context: up to 230 characters explaining why an Ontario owner or investor might follow it. Avoid price predictions or investment recommendations.
- source: approved publisher name.
- url: direct HTTPS link to that article, without tracking parameters.
- evidence: a single exact passage of 5–22 words, up to 200 characters, supporting the main fact. This is for checking and is omitted from the public card.

Publish one JSON array of five or six objects. In the connected repository, check main for automation/news/editions/YYYY-MM-DD.json using today's Toronto date. If already present, stop. Otherwise branch from current main as grok-news/YYYY-MM-DD. Add only that one JSON file, commit it and open a ready-for-review PR against main. Use the same branch and PR for any retry. Include a short list of sources in the PR description. Never push directly to main. The repository turns the JSON into branded scrolling cards, so leave the HTML, scripts, styles, permissions and workflows alone.

After opening the PR, check its result. If source or format validation fails, correct the edition on the same branch. If a permission, human-review rule or deployment setting blocks publication, report the exact setting and PR link. Report the edition as live only after the Pages deployment succeeds.
