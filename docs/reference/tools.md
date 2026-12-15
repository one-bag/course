# Tools used on the course

Everything here is already installed on the course server. This page is for afterwards, when
you set the same tools up at home and want to know what you used and in which version.

A version is written here when the guide of its practical pins it. The trainers of the other
practicals add theirs. The version matters: the same command with a different version, or with
a different database, can give a different answer.

## Day 1, reads, QC and SNPs

| Tool | What it does | Version |
| --- | --- | --- |
| `FastQC` | Quality report for a set of reads | to add |
| `MultiQC` | Combines many QC reports into one | to add |
| `nanoQC` | Quality report for Nanopore reads | to add |
| `fastp` | Trimming and filtering, fast | to add |
| `Trimmomatic` | Trimming and filtering, Illumina | to add |
| `Snippy` | Variant calling against a reference | to add |
| `snp-sites` | Pulls the variable sites out of an alignment | to add |
| `vSNP 3.0` | SNP calling and reporting pipeline | to add |

## Day 2, assembly

| Tool | What it does | Version |
| --- | --- | --- |
| `SPAdes` | De novo assembler | to add |
| `Unicycler` | Assembly pipeline, short and long reads | to add |
| `QUAST` | Assembly statistics | to add |
| `CheckM2` | Completeness and contamination | to add |
| `BUSCO` | Completeness from expected single-copy genes | to add |

## Day 3, annotation and pan-genome

| Tool | What it does | Version |
| --- | --- | --- |
| `Prokka` | Genome annotation | 1.15.6 |
| `Bakta` | Genome annotation, needs a large database | 1.12.2 |
| `Roary` | Pan-genome from annotated genomes | 3.13.0 |
| `Panaroo` | Pan-genome, stricter about errors | 1.8.1 |
| `Mauve` | Whole-genome alignment, graphical | progressiveMauve, snapshot 2015-02-13 |
| `MUMmer` | Whole-genome alignment, for dot plots | 4.0.1 |
| `SKA2` | Split k-mer comparison | 0.5.1 |
| `wfmash` | Whole-genome mapping and alignment | 0.24.2 |

## Day 4, typing, AMR and trees

| Tool | What it does | Version |
| --- | --- | --- |
| `mlst` | Sequence typing against PubMLST schemes | to add |
| `chewBBACA` | cgMLST scheme creation and calling | to add |
| `AMRFinderPlus` | Resistance genes and point mutations | to add |
| `ResFinder` | Acquired resistance genes, point mutations (PointFinder) and predicted phenotypes | to add |
| `PlasmidFinder` | Plasmid replicon detection | to add |
| `MOB-suite` | Plasmid reconstruction and typing | to add |
| `RAxML-NG` | Maximum likelihood phylogenies | 2.0.4 |
| `IQ-TREE` | Maximum likelihood phylogenies, model selection | 3.1.4 |
| [`iTOL`](https://itol.embl.de) | Tree visualisation and annotation | on the web |
| [`Microreact`](https://microreact.org) | Trees with metadata, maps and timelines | on the web |

## Databases

A database changes over time, so its version belongs next to the result.

| Database | Used by | Version |
| --- | --- | --- |
| Bakta database | `Bakta` | the light database, `db-light` |
| AMRFinderPlus database | `AMRFinderPlus` | to add |
| ResFinder, PointFinder and DisinFinder databases | `ResFinder` | to add |
| PlasmidFinder database | `PlasmidFinder` | to add |
| PubMLST schemes | `mlst` | to add |
