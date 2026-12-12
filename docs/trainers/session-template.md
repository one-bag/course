# Add your material

A session has no page to write. It has a folder, and whatever is in the folder is the page of
the session.

```text
sessions/T1/ ... sessions/T8/    the eight talks
sessions/P1/ ... sessions/P8/    the eight practicals
```

## A talk

Put the slides in the folder of the talk, as PowerPoint, PDF, Keynote or OpenDocument. A file
with "notes" in its name is offered as notes, and the others as slides.

The page shows them inside itself: slides one at a time, with the arrow keys, a strip of small
ones and a full screen, and notes as pages to scroll. Each file is beside its viewer to
download, and a PowerPoint file also as a PDF. Export the PDF from PowerPoint and put it next
to the `.pptx` under the same name, and the slides on the site look exactly as in PowerPoint.
Whoever keeps the site then runs `python3 slides.py`, which draws the pictures the page shows.

## A practical

Put the guide in the folder of the practical as Markdown, written as you would write it for
GitHub, with its pictures beside it.

* The first title of the file is not repeated on the page, because the page already carries the
  title of the session. A "Table of Contents" list is left out too: the site lists the headings
  beside the page.
* A block marked `bash` or `sh` is shown as commands, with a Copy button. A block marked `text`
  is shown as what a command prints.
* Several Markdown files make a practical in several parts, one page each, in the order of
  their names. To choose another order, list them as `parts` in `site.toml`.
* If the guide uses a word for the reader's own folder on the server, say which one as `folder`
  in `site.toml`. The reader types their folder name once, and every command uses it.
* The page offers each Markdown file to download as it is, under its own name, and one zip
  with the Markdown and the pictures it shows.
* A file that no Markdown file links to is not published.

## Two ways to add it

* **On GitHub.** Open the folder of your session, choose **Add file** and **Upload files**, and
  commit to a new branch with a pull request.
* **From the shared Drive folder.** `python3 import_drive.py Presentaciones.zip` copies what
  every session folder of the Drive holds into `sessions/`.

## A session that has to wait

A session whose material names what an earlier practical asks the room to find out can stay
closed until its own day. Set `opens` in its entry in `site.toml`. Until that day, its page says
that the material is coming.
