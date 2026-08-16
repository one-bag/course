# ONE-BAG 2026

The course itself: **Bacterial Genomics for One Health**, from sequence analysis
to surveillance and biological insights. Four days, sixteen sessions, twelve
participants, 14 to 17 December 2026 at I2SysBio, Paterna, Valencia. Funded by
the European One Health Association.

This repository holds the teaching site. One page per session, with what a
participant will be able to do by the end of it, the tools it uses, the commands
they run and the output they should get. It is built with Material for MkDocs and
published with GitHub Pages.

The public page that advertises the course, with the application form, is a
separate repository: [one-bag/website](https://github.com/one-bag/website).

## What is here

```
mkdocs.yml                    site configuration and the navigation
docs/index.md                 the course home page
docs/before/                  what participants do before they arrive
docs/day-1/ ... day-4/        one page per day, plus one page per session
docs/reference/               tools, glossary, troubleshooting, where to go next
docs/trainers/                planning: owners, milestones, checklist, conventions
docs/assets/extra.css         the look of the site
docs/requirements.txt         pinned build dependencies
```

Every session page is a placeholder until its owner writes it. The placeholder
carries the name of the trainer preparing it and the shape the finished page will
have, so the site is navigable from the first day and the gaps are visible rather
than missing.

## If you are teaching a session

1. Find your name in [who does what](docs/trainers/owners.md).
2. Read [how a session is built](docs/trainers/how-a-session-is-built.md). It has
   the conventions that make four days taught by five people read as one course.
3. Open your session page under `docs/day-N/`, replace each TBC, and delete the
   placeholder box at the top.
4. Tick your boxes on the [delivery checklist](docs/trainers/checklist.md).

Work on a branch and open a pull request rather than pushing to `main`, so the
other four see what changed. The site rebuilds itself when it lands.

## Building the site locally

```bash
pip install -r docs/requirements.txt
mkdocs serve
```

Then open <http://127.0.0.1:8000>. The site rebuilds as you save.

Before pushing:

```bash
mkdocs build --strict
```

`--strict` turns a link to a page or a heading that does not exist into a
failure. That is what CI runs, so a renamed session is caught here rather than by
somebody following a dead link the week before the course.

## Publishing

`.github/workflows/docs.yml` builds the site on every pull request and publishes
it from `main`. Before the first push to `main`, set **Settings**, **Pages**,
**Source** to **GitHub Actions**, or the deploy step fails. On a free plan the
repository also has to be public for Pages to serve it.

## Before the course

- [ ] All sixteen sessions written, not placeholders
- [ ] Tool and database versions pinned and filled in on
      [tools](docs/reference/tools.md)
- [ ] Datasets chosen, frozen and listed on [the data](docs/before/data.md)
- [ ] Every practical run end to end on a real machine, by somebody who did not
      write it
- [ ] Participant machines built and reachable
- [ ] Joining instructions sent

The dates for each of those are on [milestones](docs/trainers/milestones.md).
