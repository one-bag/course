# Troubleshooting

The things that go wrong in a room of twelve people, and what to do about each
of them. If yours is not here, put your hand up: both trainers are in the room
for exactly this.

## I cannot log in to my machine

```
Permission denied (publickey,password)
```

* Check you are using the username you were sent, not your own.
* Check the host name, character by character.
* If you were sent a key file, it has to be readable only by you:
  `chmod 600 the-key-file`.

If it worked yesterday and not today, say so. That is a different problem and a
quicker one.

## My connection drops and I lose what was running

Anything long should be started so that it survives the connection:

```bash
tmux new -s work
```

Run your command inside it. If you get disconnected, log back in and:

```bash
tmux attach -t work
```

Detach on purpose with ++ctrl+b++ then ++d++.

## The command is not found

The tools are in an environment that has to be active. TBC: the exact command
depends on how the machines are built, and it will be in the joining
instructions and repeated on the first morning.

## I have run out of disk

```
No space left on device
```

Intermediate files from assembly and mapping are large. Check what you have:

```bash
du -sh ~/work/* | sort -h | tail
```

Delete the intermediate files of a step you have already finished, not the
inputs in `~/data/`, which are shared and read-only.

## The job is killed with no message

Almost always memory. An assembler asked for more than the machine has and the
system stopped it. Use the smaller dataset the exercise offers, or the
pre-computed result in `~/solutions/`, and carry on. Do not lose the session to
it.

## My output does not match the expected output

First, check it is the same tool version. The expected output is generated with
the versions pinned on the [tools page](tools.md), and a different version can
legitimately give a different answer.

Then check you ran it on the same input. The most common cause by far is having
trimmed a different file, or run on the raw reads instead of the processed ones.

If both match and the answer still differs, that is interesting rather than
wrong. Tell the trainer.

## I have fallen behind

Every practical ships its expected output in `~/solutions/`. Copy what you need
from there into your working folder and pick up from the step you are on. You
lose nothing that matters: the next session starts from a known good input
either way.

Ask afterwards about the part you skipped. That is what lunch is for.

## The web tools will not load

iTOL and Microreact are outside services and need the room's network. If they
are slow or blocked, the session has an offline fallback, TBC. Ask before
spending ten minutes on it.

## Something is wrong with these pages

A broken link, a command that does not work, a step that skips something.
Tell a trainer, or open an issue on
[the repository](https://github.com/one-bag/course/issues). The pages stay up
after the course, so a fix helps the next person too.
