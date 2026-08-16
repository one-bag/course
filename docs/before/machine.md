# The analysis machines

Every participant gets their own machine for the four days, with every tool
already installed and every dataset already in place. Nobody installs anything
during the course.

**Owner:** <span class="ob-owner ob-owner--tbc">TBC</span>

## What is provided

The course website advertises a virtual machine per participant on the Garnatxa
cluster. The specifics below are TBC and belong to whoever owns this page.

| | |
| --- | --- |
| Machines | 12, one per participant, plus 2 spares |
| Cores and memory each | TBC. See the note on assembly below |
| Disk each | TBC |
| Operating system | TBC |
| Access | SSH, keys or passwords TBC |
| Lifetime | From TBC until TBC, so participants can finish afterwards |

Two spares matter more than they look. A machine will fail on the Tuesday, and
the answer has to be "use this one" rather than "share with your neighbour".

## Sizing

The binding constraint is assembly. SPAdes on a bacterial isolate wants real
memory, and a machine that cannot run it turns
[practical 3](../day-2/index.md) into a demonstration.

- [ ] Ask the owner of practical 3 what the assembly actually needs, in cores,
      memory and wall time, measured rather than guessed.
- [ ] Size the machines from that, or agree that the practical assembles one
      small sample and ships the rest pre-computed.
- [ ] Check the same for Bakta and the pan-genome tools on
      [day 3](../day-3/index.md), which are database-heavy rather than
      compute-heavy.

## Software

Every tool is installed, pinned to a version, and tested. The full list, by
session, is on the [delivery checklist](../trainers/checklist.md). The versions
belong in three places at once: the machine image, the exercise sheets and the
[datasets](data.md) page.

Use one environment manager for everything rather than a mixture, so that a
participant who wants to reproduce the course at home has one thing to install.
Which one is TBC; conda or a container image are the usual answers.

Databases are part of the software, not an afterthought. Bakta, AMRFinderPlus,
PlasmidFinder and the typing schemes all ship data that changes, and all of them
have to be downloaded in advance. Some are tens of gigabytes.

## The layout every participant sees

Identical on every machine, so an exercise sheet can use absolute paths:

```
~/data/day-1/    the datasets for each day
~/data/day-2/
~/work/          where participants work
~/solutions/     expected output, readable, so somebody who falls behind can catch up
```

## Testing, before the participants arrive

- [ ] Every practical run end to end on a real machine, by somebody who did not
      write it. This is the dry run, see
      [how a session is built](../trainers/how-a-session-is-built.md).
- [ ] All twelve machines reachable from outside the institute network, tested
      from a laptop that is not on it.
- [ ] Accounts created and credentials sent, with enough time for participants to
      check them before they travel. See
      [participant laptops](laptop.md).
- [ ] A written fallback for the participant whose institution blocks SSH.

## The network in the room

Twelve people running analyses on remote machines, plus twelve browsers on day 4
uploading to iTOL and Microreact. Confirm with the venue that the room's network
can take it, and that eduroam works there. Details on
[venue and catering](../trainers/logistics/venue.md).
