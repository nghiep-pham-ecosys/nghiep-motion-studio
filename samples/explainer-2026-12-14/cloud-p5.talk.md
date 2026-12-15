<!-- Talk file of the narrated explainer for the lab-to-prod post 2026-12-15-cloud-p5 (the copy next to this file). -->
<!-- Build: MOTION_STUDIO_REF_WAV_EN=/path/to/own-voice.wav just explainer samples/explainer-2026-12-14/2026-12-15-cloud-p5 --talk samples/explainer-2026-12-14/cloud-p5.talk.md -->
Title: Lab to Prod: deploy permissions for one job only
Job: en-2026-12-14-cloud-p5-explainer
Lang: en
Narrator: Nghiep | @host

## Intro
[image image.png | The post of the day]
Host: Hello, and welcome to Lab to Prod.
Host: Today I open one post, and the work behind it.
Host: The voice you hear is my own voice, cloned by a local AI model.
Host: The post is called: deploy permissions for one job only.
Host: It is part 5 of my Cloud and DevOps notes.
Host: The card is a table with three rows.
Host: The build job: contents read, and it runs pip install.
Host: The deploy job: pages and id-token, both write.
Host: A pull request: build with strict, and no deploy.
Host: The headline: write access for one job only.
[points Today | The easy mistake | The workflow: two jobs | Why deploy needs two permissions | What a pull request does | Pinned actions | The limits and the lesson]
Host: Here is the plan.
Host: First, the easy mistake.
Host: Then the workflow, with its two jobs.
Host: Then why the deploy job needs two write permissions.
Host: Then what happens on a pull request.
Host: Then why every action is pinned to a commit.
Host: And at the end, the limits, and the lesson.

## The easy mistake
[points The easy mistake | Put pages: write at the top of the workflow | Then every job gets it | Including the job that runs pip install | source post.md]
Host: Here is the easy mistake.
Host: A docs workflow needs to publish a site.
Host: So you put pages: write at the top of the workflow.
Host: It works. But now every job gets it.
Host: That includes the job that runs pip install.
Host: And pip install downloads other people's packages.
Host: That job does not need to write anything.
[points GitHub's own warning | A compromise of a single action can be very significant | It may be able to use the GITHUB_TOKEN to write to the repository | source docs.github.com]
Host: GitHub's security guide puts it plainly.
Host: A compromise of a single action can be very significant.
Host: It may be able to use the job's token to write to the repository.
Host: And the build job installs third-party packages, so the same care applies.
Host: So the question of this post is simple.
Host: Which job really needs write access?

## The token of a job
[points The token of a job | GitHub creates a new GITHUB_TOKEN at the start of each job | It expires when the job finishes | It only works on this repository | The permissions key sets what it may do | source docs.github.com]
Host: First, a word on the token itself.
Host: At the start of each job, GitHub creates a new token for it.
Host: It is called the GITHUB_TOKEN.
Host: It expires when the job finishes.
Host: And its permissions are limited to the repository of the workflow.
Host: Actions and run commands in the job can use it.
Host: What it may do is set by the permissions key.
Host: You can set that key at the top of the workflow, for every job.
Host: Or inside one job, for that job only.
Host: This post uses both.

## The site
[points The merged work | process-sim-lab pull request 38, merged 2026-11-25 | A local Gradio demo of the week-3 flowsheet | An mkdocs site, one page per unit | Deployed to GitHub Pages by a pinned workflow | source work.yaml (psl-demo-docs)]
Host: Now, the work behind the post.
Host: process-sim-lab is my process simulation library.
Host: Last month, pull request 38 gave it a demo and a docs site.
Host: It was merged on the twenty-fifth of November.
Host: The site is built with mkdocs, with one page per unit.
Host: A GitHub workflow deploys it to GitHub Pages.
Host: That workflow is the one we read today.
[code pages.yml 1-4 | pages.yml: the header]
Host: Here is the top of the workflow file.
Host: The comment says it in two lines.
Host: Build with strict, then deploy with the official Pages actions.
Host: A pull request builds only. A push to main also deploys.
Host: And the actions are pinned by commit SHA.

## Read by default
[code pages.yml 24-29 hl 24-25 | pages.yml: the workflow default]
Host: Now the most important two lines.
Host: At the top level, the permissions block says contents: read.
Host: That is the default for every job in the workflow.
Host: The token of each job can read the repository, and nothing more.
Host: Unless a job asks for more.
Host: Below it, a concurrency group.
Host: On a pull request, a new run cancels the older run.
Host: On main, a running deploy is never cancelled.
[points GitHub's advice | Set the default to read only | Then increase permissions for single jobs | source docs.github.com]
Host: This follows GitHub's own security advice.
Host: Start with a read-only default.
Host: Then increase the permissions, as required, for single jobs.

## The build job
[code pages.yml 36-46 | pages.yml: the build steps]
Host: Here are the steps of the first job, build.
Host: It checks out the code.
Host: The checkout step sets persist-credentials to false.
Host: By default, checkout keeps the token so later git commands can use it.
Host: Here that is turned off, because no later step needs it.
Host: Then it sets up Python.
Host: Then it installs the package, with its docs extra.
Host: And then it builds the site with mkdocs, in strict mode.
Host: Notice what is missing: no permissions block.
Host: So build keeps the default, contents: read.
[code pages.yml 47-50 | pages.yml: the last step of build]
Host: The last step uploads the built site as a Pages artifact.
Host: Look at its condition.
Host: It runs only when the event is not a pull request.
Host: So a pull request never even uploads a site.

## The deploy job
[code pages.yml 52-60 hl 58-60 | pages.yml: the deploy job]
Host: Now the second job, deploy.
Host: It needs build, so it waits for build to pass.
Host: The Pages docs ask for this needs line.
Host: Without it, deploy could run alone.
Host: It would keep looking for an artifact that was never made.
Host: Its condition has two parts.
Host: The event is not a pull request, and the branch is main.
Host: Like build, it runs on Ubuntu, and it stops after ten minutes at most.
Host: And here is the only other permissions block in the file.
Host: Pages: write, and id-token: write.
[points Why these two | The Pages docs: the deploy job needs pages: write and id-token: write | pages: work with GitHub Pages | id-token: fetch an OpenID Connect token | source docs.github.com]
Host: Why these two?
Host: GitHub's Pages docs say the deploy job needs at least these two.
Host: Pages write lets the job work with GitHub Pages: here, publish the site.
Host: Id-token write lets it fetch an OpenID Connect token.
Host: The build job needs neither of them.
Host: So it does not get them.
[points One more rule | A job that lists any permission | gets none for every permission it does not list | So deploy holds only these two | source docs.github.com]
Host: There is one more rule in GitHub's workflow syntax.
Host: If you set the access for any permission, the ones you leave out are set to none.
Host: So the deploy job does not add to the default.
Host: It replaces it. Every other permission in the list is none.
[code pages.yml 61-67 | pages.yml: deploy steps]
Host: Next, the environment: github-pages.
Host: GitHub's docs name it as the default environment for Pages.
Host: An environment can carry protection rules for deployments.
Host: Its URL is the page address that the deploy step returns.
Host: Then the job has two steps.
Host: Configure Pages, then deploy Pages.
Host: It runs no pip install, and no code from the repository.
Host: It only publishes the artifact that build uploaded.

## Pull requests
[flow A pull request | pull request -> build with strict -> no upload -> no deploy]
Host: Now follow a pull request through the workflow.
Host: It starts when a pull request changes the docs, or the workflow itself.
Host: Build runs, with strict.
Host: Strict means any mkdocs warning fails the build.
Host: For example, a link to a page that does not exist.
Host: The upload step is skipped.
Host: And deploy does not run at all.
Host: A pull request can test the site, but never publish it.
[flow A push to main | push to main -> build with strict -> upload artifact -> deploy]
Host: On a push to main, the same build runs.
Host: This time it uploads the site.
Host: Then deploy, with its two write permissions, publishes it.

## Pinned actions
[code pages.yml 64-67 | pages.yml: actions pinned by SHA]
Host: One more choice in this file.
Host: Every action is pinned to a full commit SHA.
Host: The tag is only a comment at the end of the line.
Host: A tag can be moved to another commit.
Host: A commit SHA cannot.
[points Pin to a commit | GitHub: pin references to actions to a commit SHA | All five uses lines in pages.yml are pinned | A tag can move. A SHA cannot | source docs.github.com]
Host: GitHub's security guide says the same.
Host: Pin references to actions to a commit SHA in your workflow files.
Host: In this file, all five uses lines are pinned.

## Your own workflow
[points Apply it to your workflow | Add permissions: contents: read at the top | Find the job that publishes | Give it only what its docs ask for | Pin every action to a commit SHA | source post.md]
Host: How would you apply this to your own workflow?
Host: First, add a permissions block at the top, with contents: read.
Host: Second, find the job that really writes. Here, it publishes the site.
Host: Third, give it only what its own docs ask for.
Host: For GitHub Pages, that is pages write and id-token write.
Host: Fourth, pin every action to a commit SHA, with the tag as a comment.
Host: Keep the install and the build in a job without write access.

## The limits
[points The limits | Deploy publishes what build produced | So the build is still trusted | The actions themselves are not audited | Pinning only stops a tag from changing | source post.md]
Host: Now the honest part.
Host: The deploy job publishes whatever the build job produced.
Host: If a bad package changed the built pages, deploy would publish them.
Host: So the build is still trusted. It just cannot write on its own.
Host: And I have not audited the actions themselves.
Host: Pinning only stops a tag from changing under me.
Host: It does not tell me that the code at that commit is safe.

## The lesson
[points The lesson | Set the workflow default to contents: read | Give write permissions only to the job that deploys | Read by default. Write only where it deploys]
Host: So what is the lesson?
Host: Set the workflow default to contents: read.
Host: Then give write permissions only to the job that deploys.
Host: Read by default. Write only where it deploys.

## Recap
[points Recap | Top level: contents: read | build: pip install and mkdocs with strict, read only | deploy: pages and id-token write, main only | A pull request builds, never deploys | Every action pinned to a SHA]
Host: Let's recap.
Host: One workflow, two jobs, and one place for write access.
Host: The workflow default is contents: read.
Host: Build installs packages and builds the site, with a read-only token.
Host: Deploy runs only on main, and alone holds pages and id-token write.
Host: A pull request builds with strict, and never deploys.
Host: And every action is pinned to a commit SHA.
Host: Tell me: in your deploy workflows, which job holds the write permissions?
Host: And what decided it?
Host: Thanks for watching Lab to Prod. See you next time.
