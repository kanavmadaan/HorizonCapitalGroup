# Horizon Capital Group website

Extract the ZIP, then open `index.html` to preview the site. For daily Grok editions, follow **Market news setup** below. All public pages are static HTML.

## Pages

- `news.html` lists source-linked market briefs. Older editions paginate automatically.

- `index.html` introduces the firm and includes an illustrative Ontario ownership scenario.
- `our-vision.html` explains Horizon’s purpose and how introductions work.
- `investors.html` covers ownership roles, portfolio fit and communicating acquisition interests.
- `owners.html` covers succession, buyer conversations and timing disclosure.
- `perspectives.html` contains three short guides and links to three longer articles. The existing guide links continue to work.
- `customer-demand.html`, `build-or-buy.html` and `first-owner-meeting.html` are standalone articles.

The booking buttons use [Horizon’s catch-up call](https://calendly.com/horizoncapitalgroup-info/catchup-call). Logos, photos and fonts are packaged locally. The one-second scroll reveal uses `--reveal-duration` and respects the visitor’s reduced-motion preference.

## Editorial references

Horizon’s public-facing copy is original. Hypothetical businesses and conversations illustrate ownership decisions.

The Canadian research for the previous edition covered [Fengate](https://fengate.com/private-equity), [Brookfield](https://www.brookfield.com/about-us/businesses/asset-management), [Fiera Capital](https://www.fieracapital.com/en-ca/about-us/) and [ONCAP](https://oncap.com/our-approach/why-oncap-is-different).

The U.S. research informed how this edition organizes its material.

- Bessemer Investors describes business characteristics and criteria together on its [Investment Focus page](https://www.bessemerinvestors.com/investment-focus).
- Shore Capital Partners uses an introductory [private equity primer](https://www.shorecp.com/a-primer-on-private-equity) for entrepreneurs.
- Permanent Equity explains how founders can recognise [owner dependence](https://www.permanentequity.com/permanent-playbook-1/reducing-owner-dependence).
- Blackstone groups its [private markets educational material](https://www.blackstone.com/pws/blackstone-university/) by subject and audience.
- Capital Group frames its [time horizon guide](https://www.capitalgroup.com/individual/planning/getting-started-investing/risk-and-timing.html) around a reader’s goals.

## Market news setup

Grok Bot owns the recurring research and opens a content PR. GitHub reviews its exact revision and builds the latest merged edition into a horizontal carousel on the homepage and news page. Older editions move to the news archive. The five launch cards carry their original article dates. The site works without a browser-side API key.

### One-time GitHub setup

1. Commit this folder's contents to the root of your HorizonCapitalGroup repository on `main`. Include the hidden `.github/workflows` directory. Replace the earlier `market-news.yml` and `publish.py` with these versions. The older RSS schedule and its xAI secret are no longer used. If you installed another news scheduler separately, disable it to avoid running two publishers.
2. In **Settings → Pages → Build and deployment → Source**, choose **GitHub Actions**. Retain the custom domain. Under **Settings → General → Pull Requests**, enable **Allow squash merging**.
3. In **Settings → Actions → General → Workflow permissions**, enable **Allow GitHub Actions to create and approve pull requests**. Organization rules may control this setting. The workflows declare their own job permissions.
4. Under **Settings → Secrets and variables → Actions → Variables**, add `GROK_NEWS_AUTHOR` with the exact GitHub login shown as the author of Grok Bot's PR (including `[bot]` if displayed, with no @). Use a distinct bot identity when available. Keep automatic approval disabled until you have confirmed that identity. If the first PR was opened before setting the variable, have the bot close and reopen it or push a correction to trigger review.
5. In Grok Bot, connect an identity with access to this repository that can create branches and open PRs. Paste the complete text of `automation/news/grok-prompt.md` and enable the daily routine. Use a same-repository branch. A GitHub Actions bot token is unsuitable as Grok’s PR author because the reviewer is GitHub Actions. No separate xAI API key is required by the website. Confirm that your Grok account supports the routine and GitHub write actions.
6. Run the routine once and watch **Review Grok news edition** on the PR, followed by **Deploy Horizon Pages** in Actions. Open `/news.html` on your domain after the deployment job shows success. News PRs add JSON only. The generated HTML is built in the Pages deployment artifact, so open the deployed site or render locally to see a newly merged edition.

### What is automatically approved

The PR must target main, come from the configured author, and use a same-repository branch named `grok-news/YYYY-MM-DD`. The only allowed change is one new regular JSON file with the matching date. The validator compares Git objects and materializes only bounded JSON; it runs the validator and renderer from main. Older editions and executable changes require the repository's usual review process. A new edition contains five or six briefs. Automatic checks cover source links, publisher, freshness, repeated URLs and headlines, format, a supporting passage on each source page and the presence of numeric tokens. Editorial accuracy and interpretation still depend on the reporting. A blocked or inaccessible source needs replacement. See `PUBLISHERS` in the validator to extend accepted publishers through a normal reviewed change.

Only after the checks pass does GitHub Actions approve the pinned commit and request a squash merge of that same SHA. Existing branch rules still apply. Required human or CODEOWNER reviews, outside checks, stale-branch requirements, or merge queues can prevent immediate merging. This workflow supports ordinary squash merges. Do not designate the post-validation merge job as a prerequisite for its own merge. If another required check takes over five minutes, rerun the workflow once it finishes; if a human review is required, follow that policy. New commits trigger fresh validation. GitHub may ask for a human approval in Grok Bot separately depending on your account's action controls.

After the merge, the review workflow explicitly dispatches the Pages workflow. This also works when the merge is made with GitHub's built-in token, whose push would otherwise not trigger another normal push workflow. Normal pushes to main deploy as before. The deployment starts automatically; runner queues, checks and Pages propagation determine when visitors see it. If the merge succeeds but deployment fails, run **Deploy Horizon Pages → Run workflow** on main. The previous successful deployment stays available.

### Local preview

Run `python3 automation/news/publish.py` (Python 3.11+), then open `index.html` or `news.html`. The newest edition is one horizontally scrollable row with pause/play, previous/next, swipe and native scrolling. Auto-advance pauses on hover and stops for manual interaction; reduced-motion users start paused. Each archived story retains its source link.

References: [Grok Bot routines](https://docs.x.ai/grok-bot/skills-routines-and-automations), [GitHub workflow permissions](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository), [triggering follow-on workflows](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow).
