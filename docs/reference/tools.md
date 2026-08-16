# Tools used on the course

Everything here is already installed on your analysis machine. This page is for
afterwards, when you are setting the same thing up at home and want to know what
you used and which version.

Versions are TBC until the machines are built. They matter: the same command
with a different version, or a different database, can give a different answer.

## Day 1, reads, QC and SNPs

| Tool | Version | What it does | Home |
| --- | --- | --- | --- |
| `FastQC` | TBC | Quality report for a set of reads | TBC |
| `MultiQC` | TBC | Combines many QC reports into one | TBC |
| `nanoQC` | TBC | Quality report for Nanopore reads | TBC |
| `fastp` | TBC | Trimming and filtering, fast | TBC |
| `Trimmomatic` | TBC | Trimming and filtering, Illumina | TBC |
| `Snippy` | TBC | Variant calling against a reference | TBC |
| `snp-sites` | TBC | Pulls the variable sites out of an alignment | TBC |
| `vSNP 3.0` | TBC | SNP calling and reporting pipeline | TBC |

## Day 2, assembly

| Tool | Version | What it does | Home |
| --- | --- | --- | --- |
| `SPAdes` | TBC | De novo assembler | TBC |
| `Unicycler` | TBC | Assembly pipeline, short and long reads | TBC |
| `QUAST` | TBC | Assembly statistics | TBC |
| `CheckM2` | TBC | Completeness and contamination | TBC |
| `BUSCO` | TBC | Completeness from expected single-copy genes | TBC |

## Day 3, annotation and pan-genome

| Tool | Version | What it does | Home |
| --- | --- | --- | --- |
| `Prokka` | TBC | Genome annotation | TBC |
| `Bakta` | TBC | Genome annotation, needs a large database | TBC |
| `Roary` | TBC | Pan-genome from annotated genomes | TBC |
| `Panaroo` | TBC | Pan-genome, stricter about errors | TBC |
| `Mauve` | TBC | Whole-genome alignment, graphical | TBC |
| `SKA2` | TBC | Split k-mer comparison | TBC |
| `wfmash` | TBC | Whole-genome mapping and alignment | TBC |

## Day 4, typing, AMR and trees

| Tool | Version | What it does | Home |
| --- | --- | --- | --- |
| `mlst` | TBC | Sequence typing against PubMLST schemes | TBC |
| `chewBBACA` | TBC | cgMLST scheme creation and calling | TBC |
| `AMRFinderPlus` | TBC | Resistance genes and point mutations | TBC |
| `ABRicate` | TBC | Screening against several AMR databases | TBC |
| `PlasmidFinder` | TBC | Plasmid replicon detection | TBC |
| `MOB-suite` | TBC | Plasmid reconstruction and typing | TBC |
| `RAxML` | TBC | Maximum likelihood phylogenies | TBC |
| `IQ-TREE` | TBC | Maximum likelihood phylogenies, model selection | TBC |
| `iTOL` | Web | Tree visualisation and annotation | <https://itol.embl.de> |
| `Microreact` | Web | Trees with metadata, maps and timelines | <https://microreact.org> |

## Databases

These change under you, which is why the version is written down beside the
result rather than assumed.

| Database | Used by | Version | Downloaded on |
| --- | --- | --- | --- |
| Bakta database | `Bakta` | TBC | TBC |
| AMRFinderPlus database | `AMRFinderPlus` | TBC | TBC |
| PlasmidFinder database | `PlasmidFinder`, `ABRicate` | TBC | TBC |
| PubMLST schemes | `mlst` | TBC | TBC |

## Setting this up at home

The environment on your machine is TBC: one conda environment, or one container
image. Whichever it is, the recipe is published with the materials after the
course, so you can rebuild the same environment rather than reconstructing it
tool by tool.
