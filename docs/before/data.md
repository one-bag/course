# Datasets

One list for the whole course, not one per session. The four days are a chain,
so a dataset that changes on Monday changes the expected output of every day
after it.

**Owner:** <span class="ob-owner ob-owner--tbc">TBC</span>

## The rule

Every dataset is frozen by the date on the [milestones](../trainers/milestones.md)
page and does not change afterwards. If it has to change, the owner of every
session downstream is told, and every expected output is regenerated.

## The list

Fill this in as the sessions are written. Every row needs all six columns before
the freeze.

| Used by | What it is | Isolates | Size on disk | Source and accession | Licence or permission |
| --- | --- | --- | --- | --- | --- |
| Practical 1 | Raw reads for QC | TBC | TBC | TBC | TBC |
| Practical 2 | The same isolates, plus a reference genome | TBC | TBC | TBC | TBC |
| Practical 3 | Processed reads to assemble | TBC | TBC | TBC | TBC |
| Practical 4 | Assemblies, including at least one bad one | TBC | TBC | TBC | TBC |
| Practical 5 | Assemblies to annotate, plus the Bakta and Prokka databases | TBC | TBC | TBC | TBC |
| Practical 6 | An outbreak collection | TBC | TBC | TBC | TBC |
| Practical 7 | Annotated assemblies, plus typing and AMR databases | TBC | TBC | TBC | TBC |
| Practical 8 | The SNP alignment from practical 2, plus metadata to annotate the tree | TBC | TBC | TBC | TBC |

## Choosing them

**Small enough to finish, real enough to matter.** A practical that waits twenty
minutes for an assembler teaches waiting. Trim read sets down, or ship
pre-computed intermediate files and have the participants run the full thing on
one sample only.

**Public where possible.** Published data with an accession can be redistributed,
cited and reused by participants when they get home. A private collection cannot,
and it also cannot go in the published materials afterwards.

**One species, or a coherent set.** Switching organism between days costs the
room more than it looks like it will.

**Include the awkward cases.** A contaminated sample, a mixed culture, a plasmid
that fragments. The point of the course is judgement, and judgement needs
something to judge.

## Where they live

* On the analysis machines under `~/data/day-N/`, identical on every machine.
  See [the analysis machines](machine.md).
* Archived somewhere durable so the materials still work after the course. Where
  is TBC. A Zenodo deposit with a DOI is the usual answer and gives the funder
  something citable.

Datasets do not go in this repository. Git is not built for gigabytes of reads,
and a repository that carries them becomes unusable for the pages it is actually
for.

## Data protection

If any dataset comes from clinical isolates or from a real outbreak, then before
it goes anywhere:

- [ ] Confirm what may be shared, with whom, and under what terms.
- [ ] Remove every identifier, including in file names and in the metadata used
      to annotate the tree.
- [ ] Write the answer here, so the next person does not have to ask again.

This applies to anything participants are invited to bring as well. If they bring
their own genomes, say plainly what they may put on a shared machine and what
they may not. That statement belongs in the joining instructions and in
[day 1](../day-1/index.md).
