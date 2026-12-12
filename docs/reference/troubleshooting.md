# Troubleshooting

The things that go wrong most often in the room, and what to do about each of them. If yours is
not here, ask a trainer: two of them are in the room for this.

## I cannot log in to the course server

```text
Permission denied, please try again.
```

* Check the user name and the host: `ssh biouser3@bioroom.uv.es`.
* Type the password the trainers gave in the room. Nothing appears on the screen while you type
  it.

If it worked this morning and it does not work now, tell a trainer.

## My connection drops and I lose what was running

Work inside a `tmux` session, and everything that runs there survives a dropped connection. Log
in again and go back into your session:

```bash
tmux attach -t your-folder-p5
```

[The course server](../before/machine.md) explains `tmux` in full, and each guide has a section
called **If you are cut off**.

## The command is not found

The tools of a practical are in a conda environment. Each guide activates it in **Before you
start**, with two lines. For practical 5 they are:

```bash
conda activate p5
export PATH="$CONDA_PREFIX/bin:$PATH"
```

Type both lines again every time you log in again. Each practical has its own environment, and
its guide names it.

## I paste a command and nothing appears

The `tmux` pane is in copy mode. Press `q`, then paste again.
[Pasting commands inside tmux](../before/machine.md#pasting-commands-inside-tmux) has the other
two things that go wrong when you paste.

## My numbers do not match the guide

The numbers in a guide come from a dry run on the course server, and yours can differ by a few
genes.

First, check that you typed the `export PATH` line after `conda activate`. Without it, a command
can use an older copy of a tool, and the numbers change.

Then check that you ran the command on the same file as the guide.

If both match and the answer still differs, tell a trainer.

## I have fallen behind

Each exercise has a catch-up line. It copies the trainers' output of that step from
`~/course/shared/expected/` into your folder. Use it, and continue from the step the room is on.
You can ask about the part you skipped in the next break.

## The web tools will not load

iTOL, Microreact and Proksee are outside services, and they need the network of the room. If
they do not load, tell a trainer.

## Something is wrong with these pages

A broken link, a command that does not work, a step that skips something. Tell a trainer, or
open an issue on [the repository](https://github.com/one-bag/course/issues). The pages stay up
after the course, so a fix helps the next person too.
