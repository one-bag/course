# MOB-suite: plasmid reconstruction and typing in *Enterococcus faecium*

Practical guide to reconstructing and typing plasmids from a Shovill assembly and its corresponding complete genome.

---

## Contents

- [MOB-suite: plasmid reconstruction and typing in *Enterococcus faecium*](#mob-suite-plasmid-reconstruction-and-typing-in-enterococcus-faecium)
  - [Contents](#contents)
  - [1. What is MOB-suite?](#1-what-is-mob-suite)
    - [Before starting: identify the matching assemblies](#before-starting-identify-the-matching-assemblies)
  - [2. Key concepts](#2-key-concepts)
    - [MOB-suite vs. PlasmidFinder](#mob-suite-vs-plasmidfinder)
    - [Input files](#input-files)
  - [3. Activate the preinstalled environment](#3-activate-the-preinstalled-environment)
  - [4. Run MOB-suite on both assemblies](#4-run-mob-suite-on-both-assemblies)
    - [4.1 Set up the working directory and inputs](#41-set-up-the-working-directory-and-inputs)
    - [4.2 Run on the Shovill assembly](#42-run-on-the-shovill-assembly)
    - [4.3 Run on the complete genome](#43-run-on-the-complete-genome)
    - [4.4 Inspect and compare the results](#44-inspect-and-compare-the-results)
      - [Interpretation of `contig_report.txt` (Contig-Level Classification)](#interpretation-of-contig_reporttxt-contig-level-classification)
      - [Interpretation of `mobtyper_results.txt` (Reconstructed Plasmid Summary)](#interpretation-of-mobtyper_resultstxt-reconstructed-plasmid-summary)
  - [5. Inspect your own results](#5-inspect-your-own-results)
    - [Optional exercises](#optional-exercises)
  - [6. Citation and references](#6-citation-and-references)
  - [More Information](#more-information)
    - [Environment installation](#environment-installation)
    - [MOB-suite database](#mob-suite-database)
    - [Optional: `mob_typer`](#optional-mob_typer)
    - [Options reference](#options-reference)
      - [`mob_recon`](#mob_recon)
      - [`mob_typer`](#mob_typer)
      - [`mob_init` and `mob_cluster`](#mob_init-and-mob_cluster)
    - [Output files](#output-files)
      - [Main `mob_recon` files](#main-mob_recon-files)
      - [`contig_report.txt`](#contig_reporttxt)
      - [`mobtyper_results.txt`](#mobtyper_resultstxt)
      - [`mge.report.txt` and biomarker BLAST reports](#mgereporttxt-and-biomarker-blast-reports)
    - [Common issues](#common-issues)

---

## 1. What is MOB-suite?

MOB-suite is a set of tools for **typing and reconstructing plasmids from whole-genome sequencing assemblies**. It works with draft assemblies and complete genomes, independently of the assembler.

| Tool          | What it does                                                                                         | Used in this practical?                                                   |
| ------------- | ---------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| `mob_recon`   | Assigns contigs to chromosome or plasmids, groups plasmid contigs, and types reconstructed plasmids. | Yes                                                                       |
| `mob_typer`   | Types an already isolated plasmid or plasmid sequence.                                               | Optional; `mob_recon` already runs typing for its reconstructed plasmids. |
| `mob_init`    | Downloads and initializes the reference databases.                                                   | Already done on the course machine.                                       |
| `mob_cluster` | Builds or updates the reference plasmid database.                                                    | No                                                                        |

MOB-suite searches for plasmid biomarkers (replicons, relaxases, mating-pair formation genes and origins of transfer), compares sequences with reference plasmids using Mash, and combines this information to classify contigs and reconstruct plasmids.

### Before starting: identify the matching assemblies

Use the course sheet to identify the Shovill assembly and complete genome that correspond to the same strain:

<a href="https://docs.google.com/spreadsheets/d/1g90DSIxnXKAhxLUkkhcUFDC1QgYH6moRIi0QYjiAXFE/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet</a>.

## 2. Key concepts

| Concept                | Meaning                                                                                                                                                       |
| ---------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Replicon (`rep`)**   | A gene or region needed for plasmid replication; associated with an incompatibility group.                                                                    |
| **Relaxase (MOB)**     | Enzyme that initiates conjugative transfer at the origin of transfer.                                                                                         |
| **MPF**                | Mating-pair formation system that forms the conjugation channel between cells.                                                                                |
| **`oriT`**             | Origin of transfer where the relaxase acts.                                                                                                                   |
| **Predicted mobility** | `conjugative`, `mobilizable` or `non-mobilizable`, inferred from known transfer markers. Lack of markers does not prove that a plasmid cannot move in nature. |
| **MOB-suite cluster**  | Group of similar plasmids based on Mash distance.                                                                                                             |
| **`novel_<md5>`**      | Identifier for a reconstructed plasmid that is not sufficiently similar to a reference plasmid in the database.                                               |
| **Host range**         | Taxonomic range inferred from the MOB-suite database and literature.                                                                                          |

### MOB-suite vs. PlasmidFinder

|                                   | PlasmidFinder                        | MOB-suite                                                                              |
| --------------------------------- | ------------------------------------ | -------------------------------------------------------------------------------------- |
| Main question                     | Which replicons are in the sequence? | Which contigs belong to plasmids, how many plasmids are there, and how are they typed? |
| Detects replicons                 | Yes                                  | Yes                                                                                    |
| Detects relaxase, MPF and `oriT`  | No                                   | Yes                                                                                    |
| Predicts mobility and host range  | No                                   | Yes                                                                                    |
| Separates chromosome and plasmids | No                                   | Yes (`mob_recon`)                                                                      |
| Groups contigs into plasmids      | No                                   | Yes                                                                                    |
| Assigns similarity clusters       | No                                   | Yes                                                                                    |

The original MOB-recon study reported higher sensitivity and lower specificity than PlasmidFinder on draft assemblies. These are results from that study, not guaranteed performance for every genome.

### Input files

MOB-suite accepts **nucleotide FASTA**. For the files generated by Bakta, use the `.fna` genome sequence; Bakta annotation files are not input to MOB-suite.

| File               | Usable? | Reason                                        |
| ------------------ | ------- | --------------------------------------------- |
| `.fna` or `.fasta` | Yes     | Genome nucleotide sequences in FASTA format.  |
| `.faa`             | No      | Contains protein sequences.                   |
| `.gbff`, `.gff3`   | No      | Annotation files, not nucleotide FASTA input. |

For this comparison, run the corresponding Shovill assembly and complete genome from the same strain. The complete genome may contain a chromosome and separate plasmid records; a Shovill assembly may contain fragmented contigs.

## 3. Activate the preinstalled environment

The `mobsuite` environment is already prepared on the course machine. The MOB-suite database has also been initialized at `/home/biouser3/course/shared/data/p7/mob_suite_db`; setup details are in [More Information](#mob-suite-database).

```bash
# Only if creating the environment on a new machine:
# conda create -n mobsuite -c conda-forge -c bioconda mob_suite
conda activate mobsuite
```

## 4. Run MOB-suite on both assemblies

`mob_recon` is the main command for both input types. It also runs MOB-typer on the plasmids it reconstructs, so a separate typing run is not required for the comparison.

### 4.1 Set up the working directory and inputs

Use the same work/results layout as in the PlasmidFinder practical. Replace `your-folder`, `your-shovill` and `your-complete` with the appropriate course identifiers.

```bash
# Input assemblies
SHOVILL_ID="your-shovill"
COMPLETE_ID="your-complete"
SHOVILL_GENOME="/home/biouser3/course/shared/data/p7/shovill_genomes/${SHOVILL_ID}_shovill.fasta"
COMPLETE_GENOME="/home/biouser3/course/shared/data/p7/complete_genomes/${COMPLETE_ID}/${COMPLETE_ID}.fna"

# Pre-initialized MOB-suite database
MOB_DB="/home/biouser3/course/shared/data/p7/mob_suite_db"

# Course work and results directories
WORK_DIR="/home/biouser3/course/users/your-folder/work"
RESULTS_DIR="/home/biouser3/course/users/your-folder/results/mob_suite"
SHOVILL_OUT="$RESULTS_DIR/shovill_${SHOVILL_ID}"
COMPLETE_OUT="$RESULTS_DIR/complete_${COMPLETE_ID}"
mkdir -p "$WORK_DIR" "$RESULTS_DIR" # create directories if they don't exist
cd "$WORK_DIR"
```

Check that both input files exist and inspect the sequence records:

```bash
ls -lh "$SHOVILL_GENOME" "$COMPLETE_GENOME"
grep '^>' "$SHOVILL_GENOME"
grep '^>' "$COMPLETE_GENOME"
```

### 4.2 Run on the Shovill assembly

```bash
mob_recon \
  --infile "$SHOVILL_GENOME" \
  --outdir "$RESULTS_DIR/shovill_${SHOVILL_ID}" \
  --database_directory "$MOB_DB"
```

### 4.3 Run on the complete genome

Run this separately from the Shovill command so that a failure in one analysis does not prevent starting the other.

```bash
mob_recon \
  --infile "$COMPLETE_GENOME" \
  --outdir "$RESULTS_DIR/complete_${COMPLETE_ID}" \
  --database_directory "$MOB_DB"
```

The commands use MOB-suite's default analysis thresholds and filters. The separate output directories preserve all reports and reconstructed sequences from each run.

### 4.4 Inspect and compare the results

`mob_recon` creates files such as `contig_report.txt`, `mobtyper_results.txt`, `mge.report.txt`, and `plasmid_<ID>.fasta`. See [Output files](#output-files) for their contents.

As an example of how to inspect the results, we will use the results obtained from the two different assemblies of `GCF_058071585.1`.

#### Interpretation of `contig_report.txt` (Contig-Level Classification)

This file provides a **contig-by-contig breakdown** of the entire input assembly, indicating whether each individual sequence is classified as `chromosome` or `plasmid`, its assigned plasmid cluster ID (`primary_cluster_id` / `secondary_cluster_id`), basic sequence metrics (`size`, `gc`), detected plasmid markers (`rep_type`, `relaxase`, `mpf_type`, `orit`), and filtering reasons if excluded.

```bash
# The results are extense so we will show only the first 4 and last 3 lines of the Shovill assembly contig report:
(head -n 4 /home/biouser3/course/users/juse/results/mob_suite/shovill_contigs.fa/contig_report.txt; echo "..."; tail -n 3 /home/biouser3/course/users/juse/results/mob_suite/shovill_contigs.fa/contig_report.txt) | column -t -s $'\t'
```

```text
sample_id  molecule_type  primary_cluster_id  secondary_cluster_id  contig_id                                                                                                                       size    gc                   md5                               circularity_status  rep_type(s)  rep_type_accession(s)  relaxase_type(s)  relaxase_type_accession(s)  mpf_type  mpf_type_accession(s)  orit_type(s)  orit_accession(s)  predicted_mobility  mash_nearest_neighbor  mash_neighbor_distance  mash_neighbor_identification  repetitive_dna_id  repetitive_dna_type  filtering_reason
contigs    chromosome     -                   -                     contig00001 len=114441 cov=28.4 corr=0 origname=NODE_1_length_114441_cov_28.386029_pilon sw=shovill-spades/1.1.0 date=20261207  114441  0.38708155293994284  5e515cac4bc0b2ee1e02ca984969da30  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
contigs    chromosome     -                   -                     contig00002 len=108639 cov=29.3 corr=0 origname=NODE_2_length_108639_cov_29.259193_pilon sw=shovill-spades/1.1.0 date=20261207  108639  0.3791824298824547   8ad4c5e14574eb60b4c1d5a647524394  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
contigs    chromosome     -                   -                     contig00003 len=99600 cov=26.3 corr=0 origname=NODE_3_length_99600_cov_26.316265_pilon sw=shovill-spades/1.1.0 date=20261207    99600   0.3836144578313253   0537d0f7aada2d2f662cf7d727f00267  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
...
contigs    chromosome     -                   -                     contig00386 len=80 cov=91.0 corr=0 origname=NODE_381_length_80_cov_91.000000_pilon sw=shovill-spades/1.1.0 date=20261207        80      0.375                aa0a7ff10982fe15d4cb918ccbfa4d33  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
contigs    chromosome     -                   -                     contig00387 len=80 cov=88.0 corr=0 origname=NODE_382_length_80_cov_88.000000_pilon sw=shovill-spades/1.1.0 date=20261207        80      0.3375               f083ffceade2f2cf812833dd19df6782  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
contigs    chromosome     -                   -                     contig00388 len=80 cov=47.0 corr=0 origname=NODE_388_length_80_cov_47.000000_pilon sw=shovill-spades/1.1.0 date=20261207        80      0.2875               14567caaebdf77b163976388f20e4043  not tested          -            -                      -                 -                           -         -                      -             -                  -                   -                      -                       -                             -                  -                    -
```

Then you can inspect the complete genome results:

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/mob_suite/complete_GCF_058071585.1/contig_report.txt"
```

```text
sample_id            molecule_type  primary_cluster_id  secondary_cluster_id  contig_id                                                                                                     size     gc                   md5                               circularity_status  rep_type(s)                     rep_type_accession(s)  relaxase_type(s)  relaxase_type_accession(s)                        mpf_type     mpf_type_accession(s)             orit_type(s)  orit_accession(s)  predicted_mobility  mash_nearest_neighbor  mash_neighbor_distance  mash_neighbor_identification  repetitive_dna_id  repetitive_dna_type  filtering_reason
GCF_058071585.1.fna  chromosome     -                   -                     NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence                  2929583  0.3788235390497555   8747fd6ab2f9458cd5f126c9e528578f  not tested          -                               -                      -                 -                                                 -            -                                 MOBP          CP021881           -                   -                      -                       -                             -                  -                    -
GCF_058071585.1.fna  chromosome     -                   -                     NZ_JBYRGH010000002.1 Enterococcus faecium strain VREN1631 plasmid unnamed1, whole genome shotgun sequence     328766   0.35064757304587457  ef91917af475a14bd1ef1f1040a2bf9b  not tested          rep_cluster_150,rep_cluster_893  AB206333,CP003586      MOBC,MOBP,MOBP    NZ_ASWX01000006_00035,NC_007594_00036,NC_021995_00038  MPF_T,MPF_T  NC_020208_00096,NC_007594_00029   MOBP          CP021881           -                   -                      -                       -                             -                  -                    -
GCF_058071585.1.fna  plasmid        AA893               AJ333                 NZ_JBYRGH010000003.1 Enterococcus faecium strain VREN1631 plasmid unnamed2, whole genome shotgun sequence     6173     0.35525676332415357  e97884a088269619f204560a92c2168f  not tested          rep_cluster_1197                000484__AB570326_00006  MOBP              CP003585_00012                                    -            -                                 -             -                  -                   CP041274               0.000239895             Enterococcus faecium          -                  -                    -
GCF_058071585.1.fna  plasmid        AB616               AK467                 NZ_JBYRGH010000004.1 Enterococcus faecium strain VREN1631 plasmid unnamed3, whole genome shotgun sequence     5254     0.325656642558051    37223811c885a46d2bc94fcc7ced3d49  not tested          rep_cluster_1093                000346__KY595969_00008  -                 -                                                 -            -                                 -             -                  -                   CP012452               0.00322742              Enterococcus faecium          -                  -                    -
GCF_058071585.1.fna  plasmid        AA890               AJ329                 NZ_JBYRGH010000005.1 Enterococcus faecium strain VREN1631 plasmid unnamed4, whole genome shotgun sequence     4464     0.31899641577060933  e7451443fa51d37936554a8ca4669078  not tested          rep_cluster_1291                000609__KY595964_00004  -                 -                                                 -            -                                 -             -                  -                   KY595964               0.00249129              Enterococcus faecium          -                  -                    -
```

When comparing the short-read assembly (**Shovill**) against the **closed reference genome** (*Enterococcus faecium* strain VREN1631), key differences are observed in molecule reconstruction and classification:

- **1. Fragmentation vs. Continuity (`contig_id` and `size`):**
  - **Shovill (draft assembly):** The genome is fragmented into **388 contigs** (ranging from ~114 kb down to just 80 bp). This fragmentation hinders the reconstruction of complete or large plasmids, resulting in most shown fragments being classified as `chromosome` with no detected plasmid markers (`-`).
  - **Closed genome:** Consists of **5 complete sequences** (1 chromosome of ~2.93 Mb and 4 independent plasmids), allowing accurate typing of each replicon.

- **2. Plasmid Detection and Typing (`molecule_type`, `rep_type`, `relaxase`, `mpf_type`):**
  - In the closed genome, **3 small plasmids** (`AA893`, `AB616`, and `AA890`, ranging from 4.4 to 6.1 kb) are clearly identified along with their respective origins of replication (`rep_cluster`) and nearest database neighbors (*Enterococcus faecium*). Plasmid `AA893` also encodes a relaxase (`MOBP`), indicating mobilization potential.

- **3. Size-Related False Negative / Megaplasmid (`plasmid unnamed1`):**
  - In the closed genome, sequence `NZ_JBYRGH010000002.1` (328,766 bp) is annotated in NCBI as **`plasmid unnamed1`**, yet **`mob_recon` classifies it as `chromosome`**.
  - **Why does this happen?** Although it carries multiple hallmark markers of a conjugative plasmid (`rep_cluster_150/893`, `MOBC/MOBP` relaxases, `MPF_T` conjugation system, and `oriT`), its large size (~329 kb) causes the `mob_recon` algorithm to default to classifying it as chromosomal or a chromid, as it exceeds the standard plasmid size threshold.

#### Interpretation of `mobtyper_results.txt` (Reconstructed Plasmid Summary)

This file provides a **plasmid-level summary** (one row per reconstructed plasmid cluster, excluding chromosomal contigs). It aggregates the number of contigs (`num_contigs`), total reconstructed size, GC content, replicon/mobility markers, nearest reference plasmid (`mash_nearest_neighbor`), predicted mobility (`conjugative`, `mobilizable`, or `non-mobilizable`), and predicted host range.

You can use the previous commands or the following to inspect the results:

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/mob_suite/shovill_contigs.fa/mobtyper_results.txt"
tail -n +2 "/home/biouser3/course/users/juse/results/mob_suite/shovill_contigs.fa/mobtyper_results.txt" | cut -f1 | cut -d: -f2 | paste -sd,
```

```text
sample_id      num_contigs  size    gc                   md5                               rep_type(s)       rep_type_accession(s)  relaxase_type(s)  relaxase_type_accession(s)             mpf_type  mpf_type_accession(s)  orit_type(s)  orit_accession(s)  predicted_mobility  mash_nearest_neighbor  mash_neighbor_distance  mash_neighbor_identification  primary_cluster_id  secondary_cluster_id  predicted_host_range_overall_rank  predicted_host_range_overall_name  observed_host_range_ncbi_rank  observed_host_range_ncbi_name  reported_host_range_lit_rank  reported_host_range_lit_name  associated_pmid(s)
contigs:AB977  5            62608   0.31888895987733196  33480b4ac41f2484d9240decf8bef283  rep_cluster_150   AB206333               MOBP              NC_007594_00036                        MPF_T     NC_007594_00029        MOBP          CP021881           conjugative         AB206333               0.00502299              Enterococcus faecium          AB977               AK971                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
contigs:AC733  32           220135  0.3560315261089786   09c9016284115f2ccab41c24d23741f8  rep_cluster_893   CP003586               MOBC,MOBP         NZ_ASWX01000006_00035,NC_021995_00038  MPF_T     NC_020208_00096        -             -                  conjugative         CP003586               0.0229306               Enterococcus faecium DO       AC733               AM053                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
contigs:AA893  1            6169    0.3554871129842762   d91d601c0820794d5dc1e9af0131315a  rep_cluster_1197  000484__AB570326_00006  MOBP              CP003585_00012                         -         -                      -             -                  mobilizable         KY595970               0.000336872             Enterococcus faecium          AA893               AJ333                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
contigs:AB616  1            5333    0.3257078567410463   0520b8aa09dbeabdd16b9f9555985b16  rep_cluster_1093  000346__KY595969_00008  -                 -                                      -         -                      -             -                  non-mobilizable     CP012452               0.00314086              Enterococcus faecium          AB616               AK467                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
contigs:AA890  1            4460    0.31928251121076234  6258a0e2451a055dc1a7cde3170defd8  rep_cluster_1291  000609__KY595964_00004  -                 -                                      -         -                      -             -                  non-mobilizable     KY595964               0.0024636               Enterococcus faecium          AA890               AJ329                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
```

```text
AB977,AC733,AA893,AB616,AA890
```

Then inspect the complete genome results:

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/mob_suite/complete_GCF_058071585.1/mobtyper_results.txt" 
tail -n +2 "/home/biouser3/course/users/juse/results/mob_suite/complete_GCF_058071585.1/mobtyper_results.txt" | cut -f1 | cut -d: -f2 | paste -sd,
```

```text
sample_id                  num_contigs  size  gc                   md5                               rep_type(s)       rep_type_accession(s)  relaxase_type(s)  relaxase_type_accession(s)  mpf_type  mpf_type_accession(s)  orit_type(s)  orit_accession(s)  predicted_mobility  mash_nearest_neighbor  mash_neighbor_distance  mash_neighbor_identification  primary_cluster_id  secondary_cluster_id  predicted_host_range_overall_rank  predicted_host_range_overall_name  observed_host_range_ncbi_rank  observed_host_range_ncbi_name  reported_host_range_lit_rank  reported_host_range_lit_name  associated_pmid(s)
GCF_058071585.1.fna:AA893  1            6173  0.35525676332415357  e97884a088269619f204560a92c2168f  rep_cluster_1197  000484__AB570326_00006  MOBP              CP003585_00012              -         -                      -             -                  mobilizable         CP041274               0.000239895             Enterococcus faecium          AA893               AJ333                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
GCF_058071585.1.fna:AB616  1            5254  0.325656642558051    37223811c885a46d2bc94fcc7ced3d49  rep_cluster_1093  000346__KY595969_00008  -                 -                           -         -                      -             -                  non-mobilizable     CP012452               0.00322742              Enterococcus faecium          AB616               AK467                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
GCF_058071585.1.fna:AA890  1            4464  0.31899641577060933  e7451443fa51d37936554a8ca4669078  rep_cluster_1291  000609__KY595964_00004  -                 -                           -         -                      -             -                  non-mobilizable     KY595964               0.00249129              Enterococcus faecium          AA890               AJ329                 genus                              Enterococcus                       genus                          Enterococcus                   -                             -                             -
```

```text
AA893,AB616,AA890
```

Comparing both assemblies reveals how draft fragmentation affects plasmid clustering and mobility prediction:

- **1. Consistent Reconstruction of Small Plasmids (`AA893`, `AB616`, `AA890`):**
  - In both **Shovill** and the **closed genome**, these three small plasmids (~4.4 to ~6.2 kb) are recovered as single contigs (`num_contigs = 1`) with nearly identical sizes, GC content, and typing (`rep_type`, `primary/secondary_cluster_id`, and host range restricted to the genus *Enterococcus*).
  - **Mobility (`predicted_mobility`):** `AA893` is **mobilizable** (encodes a `MOBP` relaxase but lacks an `MPF` conjugation system), whereas `AB616` and `AA890` are **non-mobilizable** (carrying only `rep_cluster` sequences).

- **2. Impact of Fragmentation on the Megaplasmid (`AB977` and `AC733`):**
  - **In Shovill:** **2 additional conjugative plasmids** appear (`AB977` at ~62.6 kb across 5 contigs, and `AC733` at ~220.1 kb across 32 contigs). Together they total ~283 kb and carry the exact same markers (`rep_cluster_150`, `rep_cluster_893`, `MOBC`, `MOBP`, `MPF_T`, and `oriT`) found together in `plasmid unnamed1` (328.7 kb) of the closed genome.
  - **Why does this difference occur?** In the closed genome, `plasmid unnamed1` is a single 328.7 kb molecule that `mob_recon` misclassified as chromosomal because it exceeded the maximum plasmid size threshold. In Shovill, because it is broken into smaller pieces (less than 220 kb each), `mob_recon` **successfully detects them as plasmids**, though it splits them into two separate clusters (`AB977` and `AC733`) instead of reconstructing a single megaplasmid.

## 5. Inspect your own results

Now that you have seen an example, you can inspect your own MOB-suite results. **Use the same commands as above with your own paths or the following**:

```bash
# Use "q" to exit less.
column -t -s $'\t' "$SHOVILL_OUT/contig_report.txt" | less -S # Inspect the Shovill assembly contig report.
column -t -s $'\t' "$COMPLETE_OUT/contig_report.txt" | less -S # Inspect the complete genome contig report.
```

```bash
# Use "q" to exit less.
column -t -s $'\t' "$SHOVILL_OUT/mobtyper_results.txt" | less -S # Inspect the Shovill assembly plasmid summary.
column -t -s $'\t' "$COMPLETE_OUT/mobtyper_results.txt" | less -S # Inspect the complete genome plasmid summary.
```

Compare:

- The number of contigs assigned to chromosome and plasmids in `contig_report.txt`.
- The number and sizes of reconstructed plasmids (`plasmid_*.fasta` and `mobtyper_results.txt`).
- Whether a plasmid is represented by one sequence or several contigs in the Shovill assembly.
- Replicon, relaxase, MPF, `oriT`, mobility, cluster and nearest-neighbor results.
- Mobile genetic element hits in `mge.report.txt`, if relevant to the question being investigated.

### Optional exercises

1. **Compare with PlasmidFinder:** Do the replicons reported by MOB-suite agree with the PlasmidFinder results? What additional information does MOB-suite provide?

**Answer:**

> - **Agreement on Replicons:** Both tools detect the same underlying plasmid replicons, though they use different naming conventions. MOB-suite reports replicon clusters (`rep_cluster_150`, `rep_cluster_893`, `rep_cluster_1197`, `rep_cluster_1093`, and `rep_cluster_1291`) linked to reference accessions (e.g., `AB206333`, `CP003586`), whereas PlasmidFinder assigns canonical Inc/Rep family names (such as `repUS15`, `rep2`, `rep14a`, `rep14b`, `rep29`, etc., depending on the database version) based on sequence identity thresholds.
> - **Additional Information Provided by MOB-suite:** Unlike PlasmidFinder—which only scans contigs for known replicon sequences—MOB-suite:
>   - **Reconstructs and bins plasmids** (`plasmid_*.fasta`), grouping multiple contigs belonging to the same plasmid cluster (even contigs that do not carry a `rep` gene).
>   - **Types mobility genes**, identifying relaxases (`MOBP`, `MOBC`), mating pair formation systems (`MPF_T`), and origins of transfer (`oriT`) to predict whether a plasmid is **conjugative**, **mobilizable**, or **non-mobilizable**.
>   - **Predicts host range** and identifies the nearest reference plasmid in NCBI using Mash distances (`mash_nearest_neighbor`).
>   - **Detects rep-less plasmids** that would be completely missed by PlasmidFinder.

2. **Consider limitations:** What might a `novel_<md5>` identifier, a chromosome assignment, or a `not tested` circularity status tell you, and what can it not establish?

**Answer:**

> - **`novel_<md5>` identifier:**
>   - *What it tells you:* A sequence was classified as plasmid-derived (e.g., due to relaxase, `MPF`, or `oriT` hits), but its Mash distance to all reference plasmids in the MOB-suite database exceeds the clustering threshold, so it receives a unique hash-based cluster ID.
>   - *What it cannot establish:* It does not prove the plasmid is biologically new to science—only that it is absent from or too divergent from the current reference database, or that draft fragmentation/chimerism altered its Mash distance.
> - **`chromosome` assignment:**
>   - *What it tells you:* The contig either matched chromosomal markers or lacked sufficient plasmid-specific signatures/database similarity to be binned into a plasmid cluster.
>   - *What it cannot establish:* It does **not** guarantee the sequence is physically part of the bacterial chromosome. As seen with `plasmid unnamed1` (328.7 kb) in the closed reference genome, large **megaplasmids or chromids** can be misclassified as `chromosome` due to size cutoffs, and short plasmid fragments lacking hallmark genes in draft assemblies may also default to `chromosome`.
> - **`not tested` circularity status:**
>   - *What it tells you:* `mob_recon` did not run its internal end-overlap circularity check on those contigs (by default, circularity testing is skipped unless specific options/conditions are met, or because `GCF_058071585.1` sequences were already provided as finished linear FASTA records without assembly graph overlap headers).
>   - *What it cannot establish:* A `not tested` status neither confirms nor rules out that a molecule is physically circular in the cell; circularity must be verified using assembly graphs (e.g., Bandage/GFA), long-read overlap assemblers (e.g., Flye/Unicycler), or read-mapping across contig ends.

---

## 6. Citation and references

If you use MOB-suite, cite:

1. Robertson J, Nash JHE. *MOB-suite: software tools for clustering, reconstruction and typing of plasmids from draft assemblies.* Microb Genom. 2018;4(8):e000206. doi:10.1099/mgen.0.000206
2. Robertson J, et al. *Universal whole-sequence-based plasmid typing and its utility to prediction of host range and epidemiological surveillance.* Microb Genom. 2020;6(10):mgen000435. doi:10.1099/mgen.0.000435

Repository: <https://github.com/phac-nml/mob-suite> · Bioconda: <https://anaconda.org/bioconda/mob_suite> · License: Apache 2.0

---

## More Information

### Environment installation

The course machine already has the `mobsuite` Conda environment. On a new Linux or macOS machine, MOB-suite can be installed with Conda or Mamba; Windows users can use WSL2.

```bash
conda create -n mobsuite -c conda-forge -c bioconda mob_suite
conda activate mobsuite
mob_recon --help # or mob_recon -h
mob_recon --version # or mob_recon -V
```

The Bioconda package has dependencies including Python, pandas, NumPy, BLAST+ and Mash. Alternatives such as pip or containers are available, but are not needed for this practical.

### MOB-suite database

The course database was initialized at:

```text
/home/biouser3/course/shared/data/p7/mob_suite_db
```

It was created with:

```bash
mob_init -d /home/biouser3/course/shared/data/p7/mob_suite_db
```

The practical passes this path to `mob_recon` using `--database_directory`. MOB-suite databases are large and should not be committed to Git. `mob_init` downloads the reference data, generates Mash sketches and creates BLAST indexes.

To initialize a database on another machine, specify a directory with `-d`:

```bash
mob_init -d /path/to/mob_suite_db
```

If no database is initialized, the first invocation may download and initialize it automatically and take considerably longer. A database archive is also available from [Zenodo](https://zenodo.org/records/10304948/files/data.tar.gz?download=1). See `mob_init --help` for supported options.

### Optional: `mob_typer`

`mob_typer` is intended for already isolated plasmids. `mob_recon` automatically types each plasmid it reconstructs; use `mob_typer` separately only when exploring its behavior or typing plasmid FASTA sequences directly.

```bash
cd "$WORK_DIR"
PLASMID1=$(find "$SHOVILL_OUT" -maxdepth 1 -name 'plasmid_*.fasta' -print -quit)
cat "$SHOVILL_OUT"/plasmid_*.fasta > "$WORK_DIR/all_plasmids.fasta"

# One isolated plasmid
mob_typer \
  --infile "$PLASMID1" \
  --out_file "$WORK_DIR/typer_one_plasmid.txt" \
  --database_directory "$MOB_DB"

# Multiple plasmid records: type each sequence independently with --multi
mob_typer \
  --multi \
  --infile "$WORK_DIR/all_plasmids.fasta" \
  --out_file "$WORK_DIR/typer_multiple_plasmids.txt" \
  --database_directory "$MOB_DB"
```

Without `--multi`, multiple input sequences may be treated as one fragmented plasmid. Do not use `mob_typer` directly on a complete genome: without `--multi`, chromosome and plasmids are treated as one sequence set; with `--multi`, the chromosome is also typed as though it were a plasmid. Use `mob_recon` for complete genomes.

* **No need to run `mob_typer` after `mob_recon`:** When analyzing a whole genome or draft assembly, `mob_recon` automatically reconstructs the plasmids and runs `mob_typer` internally on each of them (outputting `mobtyper_results.txt`).
* **When to use `mob_typer`:** Only use it standalone when your input FASTA **exclusively contains already isolated plasmid sequences** (no chromosomal contigs).
  * **Default (single plasmid):** Treats all sequences in the FASTA as fragments of **one single plasmid**.
  * **`--multi` flag (multiple plasmids):** Evaluates **each FASTA record independently** as a separate plasmid.
* **Warning:** Never run `mob_typer` on a whole genome assembly—it cannot distinguish chromosomes from plasmids and will misclassify chromosomal sequences as plasmid DNA.

### Options reference

The defaults below refer to MOB-suite 3.1.9; verify them against the installed version with `mob_recon --help` and `mob_typer --help`.

#### `mob_recon`

| Option                            | Description                                            |
| --------------------------------- | ------------------------------------------------------ |
| `-h`, `--help`; `-V`, `--version` | Show help or installed version.                        |
| `-i`, `--infile`                  | Input genome or assembly in FASTA format.              |
| `-o`, `--outdir`                  | Output directory.                                      |
| `-n`, `--num_threads`             | Number of threads.                                     |
| `-s`, `--sample_id`               | Sample ID in reports; defaults to the input file name. |
| `-f`, `--force`                   | Overwrite an existing output directory.                |
| `-k`, `--keep_tmp`                | Keep temporary files.                                  |
| `--debug`                         | Print detailed debugging output.                       |

| Filter / detection option         | Description                                                         | Default   |
| --------------------------------- | ------------------------------------------------------------------- | --------- |
| `--min_length`                    | Minimum contig length for classification.                           | 1000 bp   |
| `--max_contig_size`               | Maximum contig size considered a plasmid.                           | 450000 bp |
| `--max_plasmid_size`              | Maximum size of a reconstructed plasmid.                            | 450000 bp |
| `-u`, `--unicycler_contigs`       | Read circularity information from Unicycler assembly headers.       | Disabled  |
| `-c`, `--run_overhang`            | Detect circular contigs using assembly overlaps.                    | Disabled  |
| `-b`, `--filter_db`               | FASTA database of sequences to exclude from plasmid reconstruction. | None      |
| `-g`, `--genome_filter_db_prefix` | Use a collection of closed chromosomes for chromosome depletion.    | None      |

| Threshold option                                                           | Description                                                                 | Default            |
| -------------------------------------------------------------------------- | --------------------------------------------------------------------------- | ------------------ |
| `--min_rep_ident`, `--min_mob_ident`, `--min_con_ident`, `--min_rpp_ident` | Minimum identity for replicons, relaxases, contigs and repetitive elements. | 80                 |
| `--min_rep_cov`, `--min_mob_cov`                                           | Minimum query coverage for replicons and relaxases.                         | 80                 |
| `--min_con_cov`                                                            | Minimum contig coverage by the plasmid database.                            | 60                 |
| `--min_rep_evalue`, `--min_mob_evalue`, `--min_con_evalue`                 | Maximum BLAST E-value for the corresponding searches.                       | See installed help |
| `--min_overlap`                                                            | Minimum overlap between hits.                                               | 10 bp              |
| `--primary_cluster_dist`, `--secondary_cluster_dist`                       | Mash distances for assigning primary and secondary clusters.                | 0.06 / 0.025       |

The maximum contig and plasmid sizes are version-dependent. Sequences exceeding those limits may not be classified as plasmids.

Database-related options include `--database_directory` (`-d`), `--plasmid_db`, `--plasmid_meta`, `--plasmid_mash_db`, `--plasmid_replicons`, `--plasmid_mob`, `--plasmid_mpf` and `--plasmid_orit`. Consult the installed help for their exact arguments.

#### `mob_typer`

| Option                                  | Description                                     |
| --------------------------------------- | ----------------------------------------------- |
| `-i`, `--infile`                        | FASTA containing one or more plasmid sequences. |
| `-o`, `--out_file`                      | Results report file.                            |
| `-x`, `--multi`                         | Treat each sequence as an independent plasmid.  |
| `-g`, `--mge_report_file`               | Write a mobile genetic element report.          |
| `--biomarker_report_file`               | Write biomarker BLAST results.                  |
| `-n`, `--num_threads`                   | Number of threads; default is 1.                |
| `-s`, `--sample_id`; `-k`, `--keep_tmp` | Set sample ID or retain temporary files.        |

`mob_typer` has related threshold and database options to `mob_recon`, but some defaults differ. Check `mob_typer --help` before changing them.

#### `mob_init` and `mob_cluster`

- `mob_init` downloads and initializes the databases; `mob_init -d <directory>` selects a database directory.
- `mob_cluster` builds or updates plasmid reference databases. It is outside this practical and should be used only with suitable, high-quality plasmid sequences.

### Output files

#### Main `mob_recon` files

| File                   | Contents                                                                       |
| ---------------------- | ------------------------------------------------------------------------------ |
| `biomarkers.blast.txt` | BLAST results for biomarkers in chromosome and plasmid sequences.              |
| `chromosome.fasta`     | Contigs assigned to the chromosome.                                            |
| `contig_report.txt`    | Classification and typing information for each contig.                         |
| `mge.report.txt`       | BLAST hits for mobile and repetitive elements.                                 |
| `mobtyper_results.txt` | Aggregated typing results, one row per reconstructed plasmid.                  |
| `plasmid_<ID>.fasta`   | FASTA for each reconstructed plasmid; `<ID>` is a cluster ID or `novel_<md5>`. |

No plasmid FASTA files are produced if no plasmids are reconstructed. A plasmid can also be integrated into a chromosome and may not be represented as an independent plasmid.

#### `contig_report.txt`

| Field                                                                             | Description                                                                        |
| --------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `sample_id`                                                                       | Sample ID; defaults to the input file name.                                        |
| `molecule_type`                                                                   | `plasmid` or `chromosome`.                                                         |
| `primary_cluster_id`, `secondary_cluster_id`                                      | Clusters of the nearest neighbor; usually blank for chromosome contigs.            |
| `contig_id`                                                                       | FASTA header identifying the contig.                                               |
| `size`, `gc`, `md5`                                                               | Length in bp, GC fraction and MD5 hash.                                            |
| `circularity_status`                                                              | Circularity assessment; depends on whether it was tested.                          |
| `rep_type(s)`, `rep_type_accession(s)`                                            | Replicon types and accessions.                                                     |
| `relaxase_type(s)`, `relaxase_type_accession(s)`                                  | Relaxase types and accessions.                                                     |
| `mpf_type`, `mpf_type_accession(s)`                                               | MPF type and accession(s).                                                         |
| `orit_type(s)`, `orit_accession(s)`                                               | `oriT` types and accessions.                                                       |
| `predicted_mobility`                                                              | Predicted mobility category.                                                       |
| `mash_nearest_neighbor`, `mash_neighbor_distance`, `mash_neighbor_identification` | Closest database plasmid, Mash distance and its host taxonomy.                     |
| `repetitive_dna_id`, `repetitive_dna_type`                                        | Detected repetitive element ID and class.                                          |
| `filtering_reason`                                                                | Why a contig with plasmid markers was excluded from reconstruction, if applicable. |

#### `mobtyper_results.txt`

One row per plasmid; the same report is produced by `mob_typer --out_file`.

| Field                                                                             | Description                                                              |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| `sample_id`, `num_contigs`                                                        | Sample/plasmid identifier and number of sequences making up the plasmid. |
| `size`, `gc`, `md5`                                                               | Length in bp, GC fraction and MD5 hash.                                  |
| `rep_type(s)`, `relaxase_type(s)`, `mpf_type`, `orit_type(s)`                     | Detected biomarkers and, where provided, their accessions.               |
| `predicted_mobility`                                                              | Predicted mobility category.                                             |
| `mash_nearest_neighbor`, `mash_neighbor_distance`, `mash_neighbor_identification` | Closest database match, distance and host.                               |
| `primary_cluster_id`, `secondary_cluster_id`                                      | Assigned plasmid clusters.                                               |
| `predicted_host_range_overall_rank/name`                                          | Predicted taxonomic host range.                                          |
| `observed_host_range_ncbi_rank/name`                                              | Host range represented in the MOB-suite database.                        |
| `reported_host_range_lit_rank/name`                                               | Host range reported in the literature.                                   |
| `associated_pmid(s)`                                                              | Associated PubMed identifiers.                                           |

#### `mge.report.txt` and biomarker BLAST reports

`mge.report.txt` contains one BLAST hit per row, including contig and molecule identifiers, element ID/type, coordinates, strand, query coverage, identity, E-value and bit score. It reports mobile and repetitive elements in chromosome and plasmid sequences; interpret it as a supplementary report, not a complete mobile-element annotation.

Biomarker BLAST reports contain alignment fields such as query/subject IDs and lengths, coordinates, identity, coverage, strand, E-value and bit score. Temporary reports can be retained with `--keep_tmp`; `mob_typer` can also write a biomarker report with `--biomarker_report_file`.

### Common issues

| Issue                                                               | Possible cause or solution                                                                                                  |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| First run takes a long time                                         | The database is being downloaded or initialized; use the preinstalled database or run `mob_init` beforehand.                |
| Database download fails                                             | Check network access or initialize the database from an available archive.                                                  |
| Output directory already exists                                     | Choose a new output path or use `--force` (`mob_recon`) only if overwriting is intended.                                    |
| A plasmid is classified as chromosome                               | It may lack known markers or a close database match, or exceed the configured size limits. Check contig length and reports. |
| No `plasmid_*.fasta` files appear                                   | No plasmid was reconstructed; an integrated plasmid or divergent sequence may be classified with the chromosome.            |
| Plasmids are named `novel_...`                                      | This is not an error; the sequence was not sufficiently similar to a reference plasmid.                                     |
| `mob_typer` reports one row for multiple sequences                  | Use `--multi` when each sequence represents an independent plasmid.                                                         |
| `mob_typer --multi` reports several rows for one fragmented plasmid | Omit `--multi` when the sequences together represent a single plasmid.                                                      |

**Basic checks**

1. Inspect `molecule_type` in `contig_report.txt` to see which sequences MOB-suite assigned to chromosome or plasmid.
2. Compare the number of reconstructed plasmid FASTA files with the rows in `mobtyper_results.txt`.
3. Compare plasmid sizes and contig counts between the Shovill and complete-genome runs.

**Key typing fields**

- `rep_type(s)`: replicon group; compare with PlasmidFinder.
- `relaxase_type(s)`, `mpf_type` and `orit_type(s)`: detected transfer markers.
- `predicted_mobility`: predicted transfer category. `non-mobilizable` means no recognized transfer markers were detected; it does not prove immobility in nature.
- `mash_nearest_neighbor` and `mash_neighbor_distance`: closest database match and distance; a smaller distance indicates greater similarity.
- `primary_cluster_id` and `secondary_cluster_id`: similarity clusters assigned by MOB-suite.
- `novel_<md5>`: not sufficiently similar to a plasmid in the database; it is not a stable biological identifier.
- `circularity_status`: only tested when the relevant circularity option is used. `not tested` or `incomplete` is not evidence that a known complete assembly is biologically incomplete.

The complete genome can help resolve plasmid structure that is fragmented across several Shovill contigs. Conversely, detection and assignment can differ because of assembly fragmentation, sequence content, repeated regions, database matches or MOB-suite classification limits. Treat these as hypotheses to investigate in the reports, rather than assuming that either run will always recover more plasmids.
