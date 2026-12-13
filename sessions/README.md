# Sessions

One folder per session. Whatever is in the folder of a session is its page on the
site: nothing else has to be written.

```
sessions/T1/ ... sessions/T8/    the eight talks
sessions/P1/ ... sessions/P8/    the eight practicals
```

## A talk

Put the slides in its folder, as PowerPoint, PDF, Keynote or OpenDocument. A
file with "notes" in its name is offered as notes, the others as slides. The
folder is the one here, such as `sessions/T2/`: `slides/` only holds the
pictures `slides.py` draws, and a file put there is not shown.

The page shows them, it does not only offer them: slides one at a time, with the
arrow keys, a strip of small ones and a full screen; notes as pages to scroll.
Each file is beside its own viewer to download, and a PowerPoint file also as a
PDF. For that, `python3 slides.py` draws every slide and every page once, as a
picture, into `slides/`. Run it after you add or change a file, and commit
`slides/` with it. If you export the PDF from PowerPoint yourself and put it
next to the `.pptx` under the same name, the slides are drawn from it and look
exactly as in PowerPoint.

```
sessions/T5/ONE-BAG_T5_core_accessory_pangenome.pptx
sessions/T5/ONE-BAG_T5_core_accessory_pangenome_notes.pdf
```

## A practical

Put the guide in its folder as Markdown, written as you would write it for
GitHub, with its pictures beside it.

```
sessions/P3/Session_03_Genome_Assembly.md
sessions/P3/images/GA1.png
```

* The first title of the file (`# ...`) is not repeated on the page: the page
  already carries the title of the session. A "Table of Contents" list is left
  out too, because the site lists the headings beside the page.
* A block marked `bash` or `sh` is shown as commands, with a Copy button. A
  block marked `text` is shown as what a command prints.
* Several Markdown files make a practical in several parts, one page each, in
  the order of their names. To choose another order, list them as `parts` in
  the entry of the session in `site.toml`.
* If the guide uses a word for the reader's own folder on the server, say which
  one as `folder` in `site.toml`. The reader types their folder name once and
  every command uses it.
* The page offers each Markdown file to download as it is, under its own name, and one zip
  with the Markdown and the pictures it shows.
* Files that no Markdown file links to are not published.

A guide made another way works too. A guide as one web page (`.html`) becomes
the text of the page, with its steps in the list beside it, and is also offered
as it is, to open in a tab of its own. A guide as a PDF is shown as pages to
scroll, and slides that go with the practical are shown as for a talk. A file
with "guide" in its name comes first.

```
sessions/P5/P5_guide.html
sessions/P5/P5_guide_room.pdf
sessions/P5/ONE-BAG_P5_step_by_step_v7.pptx
sessions/P5/ONE-BAG_P5_step_by_step_v7.pdf
```

## Two ways to add your material

* On GitHub: open the folder of your session, **Add file**, **Upload files**,
  and commit to a new branch with a pull request.
* From the shared Drive folder: `python3 import_drive.py Presentaciones.zip`
  copies what every session folder of the Drive holds into these folders.

Then build the site, see MAINTAINING.md at the top of the repository.

A session whose material names what an earlier practical asks the room to find
out can stay closed until its own day: `opens` in `site.toml`. That closes its
page, not its files: this repository is public, and a file committed here can be
read on GitHub at once. Such files stay in the Drive folder until their day:
`hold` in `site.toml` (see MAINTAINING.md).
