# Fact check: Lab to Prod: deploy permissions for one job only

Reviewed-by: Nghiep Pham (approved 2026-12-15; every claim re-checked against its source by an independent agent the same day)
Date: 2026-12-15
Narration: 7bcb9822cc30

Source: the lab-to-prod post 2026-12-15-cloud-p5 (https://nghiep-pham-ecosys.github.io/lab-to-prod/notes/2026-12-15-cloud-p5/) and its merged work.
Check each claim against its source, then tick it. The builder found every number below in the file and
line it names; check that the sentence uses it in the same sense.

DRAFT for Nghiep's review (written by the lane on 2026-12-15; narrated by the owner's clone): nothing is ticked, so
the gate's fact check fails until a person checks each claim, ticks it and writes their name after `Reviewed-by:`.
The post folder is the lab-to-prod copy at 3f5c9ab (x.md left out); pages.yml is `.github/workflows/pages.yml` of
process-sim-lab at 1bc957d, unchanged since the merge commit of pull request 38 (30f2b12; `git diff 30f2b12 1bc957d`
is empty for that file). The lines marked "by hand" hold a claim the number guard cannot see (no digits, or numbers
said in words).

Checked by the lane on 2026-12-15: pull request 38 with `gh pr view 38` (merged 2026-11-25, "feat: demo app and docs
site"); the W51 fact check in lab-to-prod (content/2026-W51/fact-check.md, section 2026-12-15-cloud-p5); process-sim-lab
`mkdocs.yml` (`strict: true`) and `pyproject.toml` (the `docs` extra); `gh api repos/nghiep-pham-ecosys/process-sim-lab/pages`
(build_type `workflow`); and these pages, fetched that day:

- GitHub Pages, "Using custom workflows with GitHub Pages": https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages
- GitHub Actions, "Secure use reference": https://docs.github.com/en/actions/reference/security/secure-use
- GitHub Actions, "Workflow syntax": https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- GitHub Actions, "GITHUB_TOKEN": https://docs.github.com/en/actions/concepts/security/github_token
- actions/checkout README and action.yml: https://github.com/actions/checkout
- MkDocs configuration (strict, validation defaults): https://www.mkdocs.org/user-guide/configuration/

New in the video and NOT in the post: the GITHUB_TOKEN section, GitHub's warning about a compromised action, the
`persist-credentials: false` step, the job-level rule that unlisted permissions become none, the concurrency group,
the `needs` requirement, the github-pages environment, the ten-minute timeout and the four steps to apply the rule.
Each one is a line of pages.yml or a sentence of the GitHub, checkout or MkDocs docs above.

- [x] The work behind the post: psl-demo-docs in process-sim-lab, merged 2026-11-25: A local Gradio demo runs the week-3 flowsheet (no public share), and an mkdocs site with one page per unit deploys to GitHub Pages through a pinned workflow. - source: https://github.com/nghiep-pham-ecosys/process-sim-lab/pull/38
- [x] Code card: pages.yml lines 1-4, shown unchanged - source: pages.yml:1
- [x] Code card: pages.yml lines 24-29, shown unchanged - source: pages.yml:24
- [x] Code card: pages.yml lines 36-46, shown unchanged - source: pages.yml:36
- [x] Code card: pages.yml lines 47-50, shown unchanged - source: pages.yml:47
- [x] Code card: pages.yml lines 52-60, shown unchanged - source: pages.yml:52
- [x] Code card: pages.yml lines 61-67, shown unchanged - source: pages.yml:61
- [x] Code card: pages.yml lines 64-67, shown unchanged - source: pages.yml:64
- [x] "It is part 5 of my Cloud and DevOps notes." (intro-5) - source: 5 at post.md:47
- [x] "process-sim-lab pull request 38, merged 2026-11-25" (the-site panel) - source: 2026-11-25 at work.yaml (psl-demo-docs):4, 38 at work.yaml (psl-demo-docs):3
- [x] "A local Gradio demo of the week-3 flowsheet" (the-site panel) - source: 3 at work.yaml (psl-demo-docs):5
- [x] "Last month, pull request 38 gave it a demo and a docs site." (the-site-3) - source: 38 at work.yaml (psl-demo-docs):3
- [x] By hand: the card is a table with three rows: build (contents: read, runs pip install), deploy (pages + id-token: write), pull request (build --strict, no deploy); headline "Write access for one job only" - source: post.md front matter `card:` and image.png
- [x] By hand: the easy mistake: pages: write at the top of a docs workflow gives it to every job, including the one that runs pip install - source: post.md (linkedin, first paragraph; telegram, first paragraph)
- [x] By hand: GitHub warns that a compromise of a single action can be very significant: it may be able to use the GITHUB_TOKEN to write to the repository - source: https://docs.github.com/en/actions/reference/security/secure-use ("a compromise of a single action within a workflow can be very significant, as that compromised action ... may be able to use the GITHUB_TOKEN to write to the repository")
- [x] By hand: the build job installs third-party packages, so it keeps a read-only token - source: post.md (linkedin: "It installs third-party packages, so it keeps a read-only token.")
- [x] By hand: GitHub creates a new GITHUB_TOKEN at the start of each job; it expires when the job finishes; its permissions are limited to the repository of the workflow; actions and run commands in the job use it; permissions can be set at the top level for every job or inside one job - source: https://docs.github.com/en/actions/concepts/security/github_token ("At the start of each workflow job, GitHub automatically creates a unique GITHUB_TOKEN secret"; "The GITHUB_TOKEN expires when the job finishes or after its effective maximum lifetime"; "limited to the repository that contains your workflow") and the workflow syntax page ("either as a top-level key, to apply to all jobs in the workflow, or within specific jobs"; "all actions and run commands within that job that use the GITHUB_TOKEN gain the access rights you specify")
- [x] By hand: the video says "It expires when the job finishes" without the docs' "or after its effective maximum lifetime" (at most the job time limit; this job stops after ten minutes) - source: https://docs.github.com/en/actions/concepts/security/github_token and pages.yml:57
- [x] By hand: the site is built with mkdocs, one page per unit, deployed to GitHub Pages by a workflow; merged on the twenty-fifth of November - source: work.yaml (psl-demo-docs) and pull request 38 (files docs/units/*.md, mkdocs.yml, .github/workflows/pages.yml)
- [x] By hand: the header comment: build with --strict, then deploy with the official Pages actions; a pull request builds only, a push to main also deploys; actions pinned by commit SHA - source: pages.yml:1-2
- [x] By hand: the top-level permissions block is contents: read, the default for every job; a job can ask for more - source: pages.yml:24-25 and https://docs.github.com/en/actions/reference/security/secure-use ("set the default permission for the GITHUB_TOKEN to read access only for repository contents. The permissions can then be increased, as required, for individual jobs")
- [x] By hand: the concurrency group: on a pull request a new run cancels the older run; on main a running deploy is not cancelled - source: pages.yml:27-29 (`cancel-in-progress: ${{ github.event_name == 'pull_request' }}`)
- [x] By hand: the build steps: checkout with persist-credentials false; set up Python; install the package with its docs extra; build the site with mkdocs in strict mode; build has no permissions block, so it keeps contents: read - source: pages.yml:36-46 (and lines 32-50: no `permissions:` in the build job) and pyproject.toml (`docs = ["mkdocs>=1.6,<2"]`)
- [x] By hand: by default checkout keeps the token so later git commands can use it; persist-credentials: false turns that off - source: https://github.com/actions/checkout README ("The auth token is persisted in the local git config. This enables your scripts to run authenticated git commands ... Set `persist-credentials: false` to opt-out") and action.yml (default true); "because no later step needs it" is the lane's reading of pages.yml (no later git command)
- [x] By hand: the upload step runs only when the event is not a pull request, so a pull request never uploads a site - source: pages.yml:47-48
- [x] By hand: deploy needs build; its condition is not a pull request and the branch is main; it runs on Ubuntu and stops after ten minutes at most; its only permissions are pages: write and id-token: write (the only other permissions block in the file) - source: pages.yml:52-60
- [x] By hand: the Pages docs ask for the needs line; without it a deployment may run on its own and keep searching for an artifact that has not been created - source: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages ("The needs parameter must be set to the id of the build step. Not setting this parameter may result in an independent deployment that continuously searches for an artifact that hasn't been created.")
- [x] By hand: GitHub's Pages docs say the deploy job needs at least pages: write and id-token: write; the build job needs neither - source: https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages ("The job must have a minimum of pages: write and id-token: write permissions.") and post.md ("GitHub's Pages docs say the deploy job needs those two. The build job does not.")
- [x] By hand: pages write lets the job work with GitHub Pages; id-token write lets it fetch an OpenID Connect token - source: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax (permissions table: "pages: Work with GitHub Pages"; "id-token: Fetch an OpenID Connect (OIDC) token. This requires id-token: write.")
- [x] By hand: if you set the access for any permission, the ones you leave out are set to none, so the deploy job's block replaces the default and every other permission in the list is none - source: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax ("If you specify the access for any of these permissions, all of those that are not specified are set to none.")
- [x] By hand: the environment is github-pages, GitHub's default environment for Pages; an environment can carry deployment protection rules; its URL is the page URL the deploy step returns - source: pages.yml:61-63 and https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages ("An environment must be established to enforce branch/deployment protection rules. The default environment is github-pages.")
- [x] By hand: the deploy job has two steps, configure Pages and deploy Pages; it runs no pip install and no code from the repository; it publishes the artifact that build uploaded - source: pages.yml:64-67 (only `actions/configure-pages` and `actions/deploy-pages`) and pages.yml:47-50
- [x] By hand: a pull request starts the workflow when it changes the docs or the workflow itself; build runs with strict, so any mkdocs warning fails the build, for example a link to a page that does not exist; the upload is skipped and deploy does not run - source: pages.yml:6-13 and 46-54, post.md ("so any mkdocs warning fails the check and nothing deploys"), https://www.mkdocs.org/user-guide/configuration/ (strict: "halt processing when a warning is raised"; default `validation: links: not_found: warn`) and mkdocs.yml (`strict: true`; the validation block does not change not_found)
- [x] By hand: on a push to main the same build runs, uploads the site, and deploy publishes it - source: pages.yml:14-15, 47-48 and 52-55
- [x] By hand: every action is pinned to a full commit SHA with the tag as a comment; all five uses lines are pinned; a tag can be moved, a SHA cannot - source: pages.yml:37, 40, 47, 65, 67 and https://docs.github.com/en/actions/reference/security/secure-use ("Pin references to actions to a commit SHA in your workflow files.")
- [x] By hand: the four steps to apply it (contents: read at the top; find the job that really writes, here the one that publishes; give it only what its docs ask for, here pages write and id-token write; pin every action; keep install and build in a job without write access) restate the post's lesson and the docs above - source: post.md ("set the workflow default to contents: read, and grant write permissions only to the job that deploys"; "every action is pinned to a commit SHA")
- [x] By hand: limits: deploy publishes whatever build produced, so the build is still trusted; the actions are not audited; pinning only stops a tag from changing - source: post.md (linkedin, "The limits" paragraph; facebook: "It could still change the pages it builds, so the build step is still trusted")
- [x] By hand: the lesson "Read by default. Write only where it deploys." - source: post.md front matter (`lesson:`)
- [x] By hand: the closing question (which job holds the write permissions, and what decided it) - source: post.md (linkedin)
