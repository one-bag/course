# Maintaining the course site

This file is for the trainers and for whoever looks after the site. It explains
how a session gets its page, how the site is built and how it is published. To
read the course material, go to [the course site](https://one-bag.github.io/course/)
or start from the [README](README.md).

A short Python script, `build.py`, turns this repository into the site, and
GitHub Pages publishes it.

## Add your session

A session has no page to write. It has a folder, and whatever is in the folder
is the page of the session.

```
sessions/T1/ ... sessions/T8/    the eight talks: slides as .pptx, .pdf, .key or .odp
sessions/P1/ ... sessions/P8/    the eight practicals: the guide as Markdown, with its pictures
```

The blocks keep the names of the programme: Theory 1 to Theory 8, Practical 1
to Practical 8, with the titles the programme gives them. The title a trainer
gave a guide, and the names of its files, are shown on its page too.

In a practical written in Markdown, every part of the guide under a `##` or a
`###` heading with commands to run is a step: the reader can mark it as done,
and the list beside the page ticks it and counts how many are done. A part with
only text, or only what a command prints (a block marked `text`), is not a step.

Every page of a session offers its **original files** to download as they were
made: the slides and the notes, each Markdown file under its own name, and one
zip with the Markdown and the pictures it shows. A guide that comes from
`guides/`, see below, offers its one page of HTML and its Markdown.

Slides and notes are also shown in the page. `slides.py` draws every slide and
every page of the files in `sessions/` once, as a picture, into `slides/`, and
the page shows those: slides one at a time, with the arrow keys, a strip of
small ones and a full screen; notes as pages to scroll. The search finds the
words on a slide and opens that slide.

```bash
python3 slides.py                      # after a deck is added or changed
python3 slides.py --check              # say what is missing or old, change nothing
python3 slides.py T5 --pdf slides.pdf  # draw the PowerPoint file of T5 from this PDF
```

A PDF is drawn as it is. A PowerPoint file is drawn from the PDF given with
`--pdf`, or from a PDF of the same name next to it, or else by LibreOffice,
which may place a line of text a little differently. `slides.py` needs Poppler
and Pillow, and only whoever runs it needs them: `slides/` is kept in the
repository, so the site builds without them. When a file has changed since its
pictures were drawn, `build.py` says so. A PDF with the same name as a
PowerPoint file next to it is that file, exported: the page offers it beside the
PowerPoint file and does not draw it twice.

A guide that its trainers made as one web page, such as `P5_guide.html`, is
the text of the page of its practical, like a guide written in Markdown: its
sections take the look of the site, its exercises and steps go in the list
beside the page, each step can be marked as done, and the box for the reader's
folder changes every command. `build.py` reads what is inside its `<main>`:
its header, its printed contents, its style and its script stay out, and its
pictures become files beside the page. The page itself is still offered as it
is, to open in a tab of its own. Its PDFs and slides follow the guide: the
guide in PDF as "Guide, as printed", then the guide with the answers, then the
slides. `build.py` stops if the times in the guide are not the ones in
`site.toml`. A file with "guide" in its name comes first, and a guide in PDF is
shown as pages to scroll.

A deck that is not the material of a session, such as the opening of the course,
is drawn with `--extra`. Its file stays out of the repository: only the pictures
of its slides are kept, and the slides named after `--leave-out` are not drawn.
With `--offer` the file and its PDF are kept beside the pictures and offered to
download. Give `--offer` a copy made for the room, without the slides and the
speaker notes the room should not get: it keeps the file as it is.

```bash
python3 slides.py --extra welcome Intro.pptx --pdf Intro.pdf --leave-out 8 11
python3 slides.py --extra welcome Intro_for_the_room.pptx --pdf Intro_for_the_room.pdf --offer
```

A page of `docs/` shows such a deck with
`<div class="ob-deck" data-deck="welcome/Intro"></div>`, where `welcome/Intro` is
its folder under `slides/`. The page says how many of the slides it shows, and
offers the file and its PDF when `--offer` kept them.

A page of `docs/` with `home` in its entry in `site.toml` gets a box on the home
page, above the strip of the session that is on now: the text of `home`
(`**bold**` allowed), a link to the page and the files of its slides.

A heavy picture in a guide is shown as a lighter copy. `pictures.py` writes a
WebP copy of every picture under `sessions/` of 150 kB or more into `light/`,
with the same number of pixels, and the page shows that copy. A click on the
picture opens the original, and the zip of the session carries the original.

```bash
python3 pictures.py          # after a guide with pictures is added or changed
python3 pictures.py --check  # say what is missing or old, change nothing
```

`pictures.py` needs Pillow, and `light/` is kept in the repository, so the site
builds without it.

A guide works through an example: a run such as `ERR2704678`, or a file such as
`VREN1631_Flye.fasta`. Each reader works with their own. In `site.toml`, the
`inputs` of a practical list those examples, each with a label. The page of the
practical gives each one a box, under the box of the folder. The box starts with
the example, and the name typed there takes its place in every command of the
page. The **Default** button beside it puts the example back. The text and the
outputs shown keep the example. An example that no
command uses gets no box, and `build.py` says so.

```toml
inputs = [
  { name = "ERR1557082", label = "Illumina run" },
  { name = "VREN1631_Flye.fasta", label = "Hybrid assembly (FASTA)" },
]
```

On GitHub, open the folder of your session, choose **Add file** and **Upload
files**, and commit to a new branch with a pull request. The site rebuilds
itself when the pull request lands. [sessions/README.md](sessions/README.md)
says what the site does with each kind of file.

What the trainers keep in the shared Drive folder comes in with one command:

```bash
python3 import_drive.py ~/Downloads/Presentaciones.zip
```

It copies the Markdown, the pictures the Markdown shows and the slide decks of
every session folder, and lists what it leaves behind. A folder with no session
code in its name, and the files at the top of the Drive folder, are never
copied: read them first and add them by hand if they are for the room.

Two lists in `site.toml`, under `[drive]`, say what it does not take. Each line
is a pattern on the session and the file name, such as `P6/*`.

* `hold`: stays out of the repository. The repository is public, so a file in
  it can be read on GitHub before its session, whatever `opens` says. Use it for
  a file that must not be read before its day, such as a guide that names what
  an earlier practical asks the room to find out, or one with personal data. On
  13 December the trainers chose to publish every practical at once, answers
  included; only the PowerPoint file of P2 stays out, because it names the
  students in full (the PDF in `sessions/P2/` gives their first names only).
  `import_drive.py` lists what it holds back, and `build.py` stops if a held file
  is in `sessions/`. To let a file in, take its line out of `hold`, and run
  `import_drive.py` again.
* `keep`: the copy in `sessions/` wins, because a trainer corrected it on GitHub
  after it came from the Drive folder. When the Drive folder has a different
  version, `import_drive.py` says so, and the two are compared by hand.

```toml
[drive]
hold = ["P2/*.pptx"]   # or, say, ["P8/*"] to keep practical 8 out
keep = ["P2/*", "P4/*"]
```

## The strains of the course

The top of the Drive folder holds two workbooks with one row for each strain,
`ONE-BAG_tuberculosis_strains.xlsx` and `ONE-BAG_efaecium_strains.xlsx`. They
are written for the trainers and also say what the room has to find out during
the week, so they never go into this repository as they are.

```bash
python3 strains.py ~/Downloads/Presentaciones.zip          # after a workbook changes
python3 strains.py ~/Downloads/Presentaciones.zip --check  # say what would change, and change nothing
```

`strains.py` copies into `data/` only the columns listed at its top: what a
strain is, its host, and the accessions of its reads and its assembly. A column
that is not on those lists does not reach the site. The country, the place, the
year and the study are not on them, because strains from one place, one year or
one study are easy to put together. An *E. faecium* strain goes by its course id
alone, Efm01 to Efm24. For tuberculosis the script also leaves out the lineage of
the cases and orders the cases by name. It stops if what it is about to
write names a group the room has to find. It needs `openpyxl`; the site builds
without it.

The page "The data" draws each problem and lists the strains from those files:
the numbers in the drawings are counted from the table under them.

## What is here

```
site.toml          the sixteen sessions (when, who, what), the trainers, the order of the pages
sessions/          one folder per session, see above
guides/            the guides of practicals 5, 6 and 8, see below
docs/              the pages written for the site: home, start here, reference, for trainers
build.py           everything above to HTML, into site/
art.py             every drawing on the site, as SVG written by hand
import_drive.py    brings the shared Drive folder into sessions/
strains.py         writes the two tables of strains the room may see, into data/
data/              those tables, as text and as Excel
slides.py          draws the slides and the notes of sessions/ as pictures, into slides/
slides/            those pictures, kept so that the site builds without PowerPoint
pictures.py        makes a lighter copy of the heavy pictures of the guides, into light/
card.py            draws theme/card.png, the picture a shared link to the site shows
light/             those copies
sync_guides.py     brings the guides of practicals 5, 6 and 8 in from the practicals folder
check_site.py      every link and every #section in site/ must exist
theme/             the stylesheet, the script and the typefaces, with their licences
requirements.txt   pinned build dependencies
```

A session with nothing in its folder says so on its page, with the names of the
trainers who are preparing it. The site is usable from the first day, and the
gaps are visible instead of missing.

## Building the site locally

```bash
pip install -r requirements.txt
python3 build.py --all --serve
```

Then open <http://127.0.0.1:8000>. Run the command again after a change.

Before pushing:

```bash
python3 build.py && python3 check_site.py
```

`build.py` stops on a link to a page or a picture that does not exist, and on a
trainer's page that carries a script. `check_site.py` reads the built site and
fails on any link or `#section` that goes nowhere, on a page without exactly one
title, and on em-dashes in what this repository writes itself. A trainer's own
Markdown under `sessions/` is published as it is written. That is what CI runs.

## A session that has to wait

A later practical names what an earlier one asks the room to find out. A session
with `opens = "2026-12-16"` in `site.toml` stays closed until that day, and its
page says that the material is coming.

The day is the day of the build. Nothing runs on a timer, so on the morning a
session opens, build the site again: **Actions**, **Docs**, **Run workflow**.
`python3 build.py --all` shows every session and is for reading them before the
course, never for the public site. `python3 build.py --date 2026-12-16` builds
the site as it is on that day.

The files themselves are in this repository from the day they are committed. To
keep a session out of sight until its day, commit its folder on that day.

## The guides of practicals 5, 6 and 8

**Switched off for now.** The site shows only what the shared Drive folder
holds, and `guides/` is left out of the repository by `.gitignore`. The Drive
folder now holds the three guides as a PDF for the room and as one web page,
with the slides of each practical step by step, and they come in with
`import_drive.py` like the others, all three since 13 December, with the
guides that print the answers. To
show a guide from `guides/` instead, take the `#` off `guide = "p5"` in its
session in `site.toml`, and take `guides/` out of `.gitignore`.

These three guides are written and tested in the practicals folder, next to
their slides and their dry runs. `sync_guides.py` copies each `guide.md`, its
pictures, what its commands printed in the dry run, and the converter the guides
are built with, into `guides/`. The site builds the page from that, so the
commands on the site are the commands of the dry run.

```bash
python3 sync_guides.py          # after a guide changes
python3 sync_guides.py --check  # say what would change, and change nothing
```

On these pages the reader also ticks each step as it is done, and finds the
answers folded. The search does not read the folded answers.

## Writing the pages of docs/

Write Markdown as you would on GitHub, and link to other pages by their `.md`
file: `[the course server](../before/machine.md)`. A new page needs a file under `docs/` and
one line in `site.toml`; the build refuses a page that is in one and not the
other.

## How the site looks

White, with room to breathe, and the same course as the public website: its logo
(`theme/logo.svg` in the bar, `theme/logo-full.svg` on the home page, with a
version for the dark theme), its colours, its typefaces and its square corners,
copied value by value into the top of `theme/style.css`. Each colour means one
thing on every page, as in the programme of that website: sky for a talk, lime
for a practical and for what is done, orange for what you press and for what is
on now. A session is told by a line of its colour on the left and the faintest
wash of it; the pages stay white. Each trainer has the colour the public website
gives them.

Every other drawing is SVG written by hand in `art.py`: the icons, one drawing
for each of the eight stops of the week, from loose reads to a tree, and the
bag. The bag is the mascot: a backpack with a face, arms and legs, drawn like a
sticker, with the loop of the course logo on its pocket and a small bacterium
hanging from its zip. It moves: awake, it sways, blinks, waves and lets short
reads out, its eyes follow the pointer on the home page, and it jumps when
pressed; on a session that is not up yet it rocks while reads are packed into
it; on a page that does not exist it sleeps. A reader who asked their system for
less motion sees it still.

A link to the site that is shared in a chat shows a picture, `theme/card.png`:
the logo, the headline and the bag. `python3 card.py` draws it again from
`site.toml`. It needs Google Chrome and Pillow; the picture is kept in the
repository.

During the course the home page shows which session is on and how long is left.
To see it on any other day, add `?now=2026-12-16T11:40` to the address.

## Publishing

`.github/workflows/docs.yml` builds and checks the site on every pull request and
publishes it from `main`. `main` is protected: a change reaches it through a
pull request, and the pull request can be merged once its check **Build the
site** has passed. This holds for the administrators of the repository too. Before the first push to `main`, set **Settings**,
**Pages**, **Source** to **GitHub Actions**, or the deploy step fails. On a free
plan the repository also has to be public for Pages to serve it.

The built site is plain files with relative links, so it can also be copied as
it is to any web server.
