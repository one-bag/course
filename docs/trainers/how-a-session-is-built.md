# How a session is built

Four days taught by five people can feel like one course or like five courses in
a row. The difference is almost entirely conventions, and they are all on this
page.

## The shape of a session

**A theory block is 75 minutes.** Nobody speaks for 75 minutes. Plan about 50
minutes of material and let questions take the rest. If you have more than 50
minutes of slides, you have a practical hiding in your theory.

**A practical is 105 minutes.** Roughly 20 minutes of walkthrough at the front,
then everybody working while both trainers move around the room. Not 105 minutes
of following along: people who fall behind at minute 15 of a lockstep practical
are lost for the remaining 90.

**Every practical has a checkpoint every 20 minutes.** A command whose output a
participant can compare against the sheet. Somebody who is lost then knows it,
and so do you.

## The file layout

```
materials/
  day-1/
    theory-1/
      slides.pdf
      slides.key or slides.pptx or slides.md   # the source, whatever you use
    practical-1/
      exercise.md          # what the participant follows
      expected-output/     # what they should get
      solutions.md         # for the trainers
  day-2/
    ...
```

One folder per session, named after the session, not after the person. Slides go
in as PDF as well as in their source format. Both are published on the session
page and on the [theory](../theory.md) page: the PDF to read in the browser, the
PowerPoint to download and keep. Anything else in a practical's folder is listed
for download on its page, except files whose name starts with `solution`, which
stay with the trainers.

## Writing an exercise sheet

Write it as if the reader is stuck. They usually are.

* **Every command in full.** No `...`, no "as before", no "adjust the path".
  A participant who mistypes a path loses ten minutes and the thread.
* **Say what should happen after each command.** "This takes about two minutes
  and prints a table with one row per sample."
* **Show the expected output.** Not a description of it, the actual thing, or a
  file they can compare against.
* **One idea per step.** If a step has an "and" in it, it is two steps.
* **Say what to do when it fails.** The three failures you saw in the dry run
  are the three failures that will happen in the room.

Absolute paths on the shared machines, not relative ones. `~/data/day-1/` exists
for everybody; `../../data` depends on where somebody happens to be standing.

## Slides

* Legible from the back of the room. Nothing smaller than 24 point.
* A command on a slide is a command somebody will copy by hand. Keep it short
  enough to be copied by hand, or put it in the exercise sheet instead.
* Screenshots of tool output are fine and often better than the tool itself.
* Say the tool version you are showing. Output changes between versions and
  somebody will run yours next year.

## Tools and versions

Every tool a session uses is pinned to a version, and the version goes in three
places: the exercise sheet, the [datasets](../before/data.md) page and the machine
image. A practical written against an unpinned tool is a practical that breaks
without anybody touching it.

Databases count as versions. AMRFinderPlus, Bakta, PlasmidFinder and the typing
schemes all change under you.

## The dry run

Every practical is run end to end, on the machine the participants will use, by
somebody who did not write it, and timed. This is not a formality. It is the
step that catches:

* the tool that is on your laptop and not on the machine,
* the path that only exists in your home directory,
* the download that takes four minutes on your network and forty on theirs,
* the exercise that takes 130 minutes in a 105-minute slot.

Book it, do it, and write down how long it actually took. See
[milestones](milestones.md) for when.

## Licensing and reuse

Materials are published after the course so participants can go back to them and
so the funder can see what was delivered. Write with that in mind:

* Use figures you have the right to publish, or make your own.
* Attribute anything borrowed, on the slide it appears on.
* No participant data, no unpublished data belonging to somebody who has not
  agreed, no patient identifiers anywhere, at any point, including in file
  names.

The licence for the published materials is TBC. Agree it at the first meeting,
because it is easier to write to a licence than to relicense afterwards.
