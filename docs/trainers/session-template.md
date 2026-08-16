# Session template

Copy the block below into a new page under `docs/programme/`, or into your
exercise sheet, and fill it in. Every heading exists because somebody once
turned up without that piece.

## The template

```markdown
# Practical N, <what the participant will be able to do>

<span class="ob-when">HH:MM to HH:MM</span>
Owner <span class="ob-owner">XX</span>, second <span class="ob-owner">YY</span>

## Learning outcomes

By the end of this session a participant can:

1. <verb> <object>, for example "run FastQC on a set of reads and read the report"
2. ...
3. ...

Three is a good number. Five is a different session.

## Before you start

- Logged in to the machine, see the joining instructions
- Data at `~/data/day-N/`
- Tools: <tool> <version>, <tool> <version>

## Steps

### 1. <what this step achieves>

`​`​`bash
<the full command, no ellipses>
`​`​`

Takes about <n> minutes. You should see <what appears>.

**Checkpoint.** <a command whose output can be compared, and what it should say>

### 2. ...

## If it goes wrong

| What you see | What it means | What to do |
| --- | --- | --- |
| <the error> | <the cause> | <the fix> |

## Expected output

<the actual file, or a path to it on the machine>

## If you finish early

<one extension that is genuinely optional and does not gate the next session>
```

## Filling it in

**Learning outcomes start with a verb the participant does, not one you do.**
"Explain why N50 is a poor measure on its own" is an outcome. "Cover assembly
metrics" is a table of contents.

**The "if it goes wrong" table is written after the dry run,** not before. Before
the dry run you are guessing; after it you know the three things that actually
broke.

**"If you finish early" is not optional.** In a room of twelve there will be
somebody done in half the time, and an unoccupied fast participant becomes a
second trainer or a distraction, depending on whether you gave them something.

## The owner badge

The badges used on the programme pages are plain HTML, so they work anywhere on
this site:

```html
Owner <span class="ob-owner">MC</span>
Owner <span class="ob-owner ob-owner--tbc">TBC</span>
```

Grey means somebody owns it. Orange means nobody does yet.
