<picture>
  <source media="(prefers-color-scheme: dark)" srcset="theme/logo-full-dark.svg">
  <img src="theme/logo-full.svg" width="520" alt="ONE-BAG. Bacterial Genomics for One Health: from sequence analysis to surveillance and biological insights">
</picture>

# ONE-BAG 2026

This repository holds the material of **Bacterial Genomics for One Health**, a
four-day course on the analysis of bacterial genomes. The course takes place
from 14 to 17 December 2026 at I2SysBio, in Paterna, Valencia.

## Read the material on the course site

**<https://one-bag.github.io/course/>**

The site has one page for every talk and every practical. A talk shows its
slides and its notes. A practical shows its guide, with every command. You do
not need to download this repository to follow the course.

| If you look for | Open |
|---|---|
| What to bring to the course | [What to bring](https://one-bag.github.io/course/before/laptop/) |
| How to log in to the course server | [The course server](https://one-bag.github.io/course/before/machine/) |
| The two problems of the week and the sequences you will analyse | [The data](https://one-bag.github.io/course/before/data/) |
| The slides and the notes of the talks | [Every talk](https://one-bag.github.io/course/theory/) |
| The guides of the practicals | [Every practical](https://one-bag.github.io/course/practicals/) |
| The tools and their versions | [Tools used on the course](https://one-bag.github.io/course/reference/tools/) |
| The meaning of a term | [Glossary](https://one-bag.github.io/course/reference/glossary/) |
| What to do when a command fails | [Troubleshooting](https://one-bag.github.io/course/reference/troubleshooting/) |

## The programme

Every day has two talks and two practicals. Each practical uses what the talk
before it explains. The first day opens with a short welcome.

| Day | Starts | Session | Title |
|---|---|---|---|
| **Mon 14** | 09:25 | Welcome | [The opening of the course](https://one-bag.github.io/course/day-1/welcome/) |
|  | 09:30 | Theory 1 | [Understanding raw reads and QC](https://one-bag.github.io/course/day-1/theory-1/) |
|  | 11:15 | Practical 1 | [Raw read QC and read processing](https://one-bag.github.io/course/day-1/practical-1/) |
|  | 14:00 | Theory 2 | [Core-genome and reference-based SNPs](https://one-bag.github.io/course/day-1/theory-2/) |
|  | 15:45 | Practical 2 | [SNP calling and SNP alignment](https://one-bag.github.io/course/day-1/practical-2/) |
| **Tue 15** | 09:30 | Theory 3 | [De novo assembly and assembly QC](https://one-bag.github.io/course/day-2/theory-3/) |
|  | 11:15 | Practical 3 | [Assembly and quality evaluation](https://one-bag.github.io/course/day-2/practical-3/) |
|  | 14:00 | Theory 4 | [Assembly case studies](https://one-bag.github.io/course/day-2/theory-4/) |
|  | 15:45 | Practical 4 | [Reading and rescuing assembly output](https://one-bag.github.io/course/day-2/practical-4/) |
| **Wed 16** | 09:30 | Theory 5 | [Core, accessory and pan-genome](https://one-bag.github.io/course/day-3/theory-5/) |
|  | 11:15 | Practical 5 | [Annotation and pan-genome](https://one-bag.github.io/course/day-3/practical-5/) |
|  | 14:00 | Theory 6 | [Aligning assemblies](https://one-bag.github.io/course/day-3/theory-6/) |
|  | 15:45 | Practical 6 | [Outbreak case studies](https://one-bag.github.io/course/day-3/practical-6/) |
| **Thu 17** | 09:30 | Theory 7 | [MLST, cgMLST, AMR and plasmids](https://one-bag.github.io/course/day-4/theory-7/) |
|  | 11:15 | Practical 7 | [Typing, AMR and plasmid annotation](https://one-bag.github.io/course/day-4/practical-7/) |
|  | 14:00 | Theory 8 | [Phylogenetic trees](https://one-bag.github.io/course/day-4/theory-8/) |
|  | 15:45 | Practical 8 | [Tree building and visualisation](https://one-bag.github.io/course/day-4/practical-8/) |

A session whose material is not ready yet says so on its page.

## Where the material is in this repository

| Folder | What it holds |
|---|---|
| [`sessions/`](sessions/) | The material of each session, as its trainers wrote it. `T1` to `T8` are the talks and `P1` to `P8` are the practicals. |
| [`slides/`](slides/) | The slides and the notes of the talks, drawn as pictures so that the site can show them. |
| [`data/`](data/) | The tables of the strains that the course analyses. |
| [`docs/`](docs/) | The pages written for the site: the home page, Start here, the reference pages and the page for trainers. |

GitHub shows a Markdown file as a page, so you can also read a guide here. Open
the folder of the practical in [`sessions/`](sessions/) and click its `.md` file.
The course site shows the same guide, with a button to copy each command.

The other files build the site. [MAINTAINING.md](MAINTAINING.md) explains them.

## For trainers

Put the material of your session in its folder under [`sessions/`](sessions/)
and open a pull request. The site is built again when the pull request is
merged. [Add your material](https://one-bag.github.io/course/trainers/session-template/) says what the site
does with each kind of file, and [MAINTAINING.md](MAINTAINING.md) has the details.

## About the course

ONE-BAG 2026 is funded by the European One Health Association and hosted at
I2SysBio, University of Valencia-CSIC. The trainers are listed on
[the home page of the course site](https://one-bag.github.io/course/#the-trainers). The public page of the
course is <http://onebag.uv.es>.

The licence of this repository is in [LICENSE](LICENSE).
