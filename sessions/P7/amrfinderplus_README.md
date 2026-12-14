# AMRFinderPlus: detecting resistance genes in a closed *Enterococcus faecium* genome

Practical guide for the bioinformatics course. Goal: install AMRFinderPlus, run it on **one genome** annotated with Bakta, and interpret the results.

---

## Contents

- [AMRFinderPlus: detecting resistance genes in a closed *Enterococcus faecium* genome](#amrfinderplus-detecting-resistance-genes-in-a-closed-enterococcus-faecium-genome)
  - [Contents](#contents)
  - [1. What does AMRFinderPlus do?](#1-what-does-amrfinderplus-do)
  - [2. Recommended installation (without Docker)](#2-recommended-installation-without-docker)
    - [2.1 Create the environment](#21-create-the-environment)
    - [2.2 Download the database](#22-download-the-database)
    - [2.3 Verify the installation](#23-verify-the-installation)
  - [3. Input](#3-input)
    - [Run modes](#run-modes)
  - [4. Basic usage](#4-basic-usage)
    - [4.0 Preparation](#40-preparation)
    - [4.1 Minimal run (genome only)](#41-minimal-run-genome-only)
    - [4.2 Combined run with Bakta files (recommended)](#42-combined-run-with-bakta-files-recommended)
    - [4.3 Compare the two modes](#43-compare-the-two-modes)
    - [4.4 Example with sequencing data (optional)](#44-example-with-sequencing-data-optional)
    - [4.5 Useful options](#45-useful-options)
  - [5. Expected output](#5-expected-output)
    - [Main columns](#main-columns)
    - [The `Method` column](#the-method-column)
    - [View the table in a readable format](#view-the-table-in-a-readable-format)
    - [How to interpret the results](#how-to-interpret-the-results)
  - [6. Common problems](#6-common-problems)
  - [7. Citation](#7-citation)

---

## 1. What does AMRFinderPlus do?

AMRFinderPlus is the **NCBI** tool for identifying the following in assembled protein and/or nucleotide sequences:

- **Acquired antimicrobial resistance (AMR) genes.**
- **Point mutations** associated with resistance (only in curated organisms, and only when `--organism` is specified).
- With the `--plus` option, **stress resistance** genes (biocides, metals, heat, acid) and **virulence factors** for some organisms.

It compares the sequence against the NCBI reference database using BLAST and HMMER, and uses a hierarchical gene-family tree to name new sequences.

**What it does not do:**

- **It does not detect plasmids.** It reports genes and mutations, not replicons. However, in a closed genome, the `Contig id` column in the results indicates **which molecule** (chromosome or plasmid) each gene is on.
- **It does not predict phenotype.** It reports the presence or absence of genes and mutations; the presence of a gene does not mean that the bacterium is resistant.

---

## 2. Recommended installation (without Docker)

The official wiki recommends **conda/Bioconda**, which installs AMRFinderPlus together with its dependencies (BLAST and HMMER). Docker is available as an alternative, but **is not needed** for this exercise.

> **Operating system:** Linux or macOS. On Windows, use WSL2 (Ubuntu). On a Mac with an ARM processor (M1/M2/...), Bioconda does not have BLAST for `osx-arm64`, so installation requires a different procedure (see the wiki instructions).

If you do not have conda, install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Miniforge](https://github.com/conda-forge/miniforge) and restart the terminal.

### 2.1 Create the environment

```bash
conda create -y -c conda-forge -c bioconda -n amrfinder --strict-channel-priority ncbi-amrfinderplus
conda activate amrfinder
```

- `-n amrfinder`: name of the isolated environment.
- `-c conda-forge -c bioconda`: download channels.
- `--strict-channel-priority`: prevents mixing package versions from different channels.

### 2.2 Download the database

```bash
amrfinder -u
```

Downloads the **latest database version** (internet access required) and indexes it. It is recommended to run this **before** the class.

### 2.3 Verify the installation

```bash
amrfinder -h
amrfinder -V # software and database versions
amrfinder -l | grep -i enterococcus # organisms available for -O
```

> **Reproducibility:** when publishing results, report both the software **and** database versions. `amrfinder -V` provides both.

---

## 3. Input

AMRFinderPlus accepts three file types, each of which corresponds to a Bakta output file:

| Bakta file  | Option | Contents                       | Required?           |
| ----------- | ------ | ------------------------------ | ------------------- |
| **`.fna`**  | `-n`   | Assembled genome (nucleotides) | One of `-n` or `-p` |
| **`.faa`**  | `-p`   | Annotated proteins             | One of `-n` or `-p` |
| **`.gff3`** | `-g`   | Protein coordinates            | Combined mode only  |
| `.gbff`     | —      | Not used                       | —                   |

**Genome path for this exercise**:

```
path/to/GCF_000250945.2_ASM25094v2.{fna,faa,gff3}
```

### Run modes

| Mode           | Input              | Characteristics                                      |
| -------------- | ------------------ | ---------------------------------------------------- |
| **Nucleotide** | `-n`               | BLASTX search (translation); does not use HMM        |
| **Protein**    | `-p`               | BLASTP + HMMER; `-g` supplies coordinates            |
| **Combined**   | `-n` + `-p` + `-g` | Most sensitive and complete; **recommended by NCBI** |

> **Sequencing data (reads):** AMRFinderPlus **does not accept reads** (FASTQ) directly, only assembled sequences or proteins. Assemble the reads first (see section 4.4).

---

## 4. Basic usage

### 4.0 Preparation

```bash
# Set the working directory and create a results folder.
WORK_DIR=~/course/users/your-folder/work
mkdir -p "$WORK_DIR/results"
cd $WORK_DIR

# Define the paths to the Bakta output files (genome, proteins, and GFF3).
FNA=/path/to/GCF_000250945.2_ASM25094v2.fna
FAA=/path/to/GCF_000250945.2_ASM25094v2.faa
GFF3=/path/to/GCF_000250945.2_ASM25094v2.gff3
# Define a sample name based on the genome file name.
BASE=$(basename $FNA .fna)
```

### 4.1 Minimal run (genome only)

```bash
# Set the organism for point mutation screening (curated organisms only).
amrfinder \
    -n $FNA \
    -O Enterococcus_faecium \
    --name $BASE \
    -o results/amrfinder_nucleotide.tsv
```

- `-n`: genome in nucleotide format (`.fna`).
- `-O Enterococcus_faecium`: enables **point mutation** screening for the species. Without this option, only genes are searched.
- `--name $BASE`: adds a first column with the sample identifier.
- `-o`: output file (if omitted, results are printed to the screen).

### 4.2 Combined run with Bakta files (recommended)

```bash
amrfinder \
    -n $FNA \
    -p $FAA \
    -g $GFF3 \
    -a bakta \
    -O Enterococcus_faecium \
    --plus \
    --name $BASE \
    --threads 4 \
    -o results/amrfinder_combined.tsv
```

- `-p` and `-g`: Bakta proteins and coordinates. In this mode, `-n` must be the **genome**, not the coding sequences.
- `-a bakta` (`--annotation_format`): tells AMRFinderPlus how to match the GFF identifiers to those in the protein FASTA **using Bakta's format**. The documentation considers this option experimental (so any error should be reported); without it, combined mode may fail because there is no standard for matching these files.
- `--plus`: adds stress and virulence genes (`Scope = plus` column).
- `--threads`: number of threads.

### 4.3 Compare the two modes

```bash
wc -l results/amrfinder_*.tsv
```

Combined mode may provide more information (for example, HMM hits) and, with `--plus`, rows of type `STRESS` or `VIRULENCE`. Comparing the two files shows the effect of adding proteins and using `--plus`.

### 4.4 Example with sequencing data (optional)

AMRFinderPlus requires an assembly. With Illumina *paired-end* reads, assemble them first, for example with SPAdes (available through conda; **not part of AMRFinderPlus**):

```bash
# Install SPAdes (if not already installed).
conda install -n amrfinder -c conda-forge -c bioconda spades
spades.py --isolate -1 reads_R1.fastq.gz -2 reads_R2.fastq.gz -o spades_out
amrfinder -n spades_out/contigs.fasta -O Enterococcus_faecium --name sample -o results/amrfinder_reads.tsv
```

> With fragmented assemblies, `PARTIAL_CONTIG_END` hits (genes truncated at the edge of a contig) are more common.

### 4.5 Useful options

| Option                      | Function                                                                                                                                                                                                                                                                                             |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `-n`, `-p`, `-g`            | Inputs: nucleotides, proteins, GFF                                                                                                                                                                                                                                                                   |
| `-a`, `--annotation_format` | Annotator format (`bakta`, `prokka`, `pgap`, `genbank`...)                                                                                                                                                                                                                                           |
| `-O`, `--organism`          | Organism for point mutations and filtering non-informative genes. `amrfinder -l` lists the valid values                                                                                                                                                                                              |
| `--plus`                    | Includes stress and virulence genes                                                                                                                                                                                                                                                                  |
| `-u`                        | Updates the database                                                                                                                                                                                                                                                                                 |
| `-V`                        | Software and database versions                                                                                                                                                                                                                                                                       |
| `--name`                    | Adds a column with the sample identifier                                                                                                                                                                                                                                                             |
| `-o`                        | Output file                                                                                                                                                                                                                                                                                          |
| `--threads`                 | Number of threads                                                                                                                                                                                                                                                                                    |
| `--nucleotide_output`       | Generates a FASTA file containing the nucleotide regions identified in the input assembly (`-n`), including the full aligned regions for point mutations.                                                                                                                                            |
| `--protein_output`          | Generates a FASTA file containing the identified proteins selected from the input protein FASTA file (`-p`). Does not translate nucleotide hits into proteins.                                                                                                                                       |
| `--mutation_all`            | Generates an additional report with genotypes at all positions screened for point mutations, including susceptible variants and positions where no genotype could be determined.                                                                                                                     |
| `-i`, `--ident_min`         | Minimum amino acid identity for BLAST-based hits. By default, AMRFinderPlus uses curated thresholds for each gene or family, or 0.9 when no curated threshold exists. Explicitly setting this parameter overrides curated identity thresholds; changing it is not recommended without justification. |
| `-c`, `--coverage_min`      | Minimum proportion of the reference sequence covered by a BLAST alignment. Default: 0.5 (50%)                                                                                                                                                                                                        |
| `--print_node`              | Adds a Hierarchy node column containing the identifier of the node assigned to each hit in the AMRFinderPlus reference gene hierarchy.                                                                                                                                                               |

Get the full list with `amrfinder -h` or `amrfinder --help`.

---

## 5. Expected output

The result is a **TSV table** (tab-separated) with **one row per detected element** (gene or mutation).

### Main columns

| Column                                                  | Meaning                                                                                                |
| ------------------------------------------------------- | ------------------------------------------------------------------------------------------------------ |
| `Name`                                                  | Sample identifier (only when `--name` is used)                                                         |
| `Protein id`                                            | Protein or sequence identifier                                                                         |
| `Contig id`, `Start`, `Stop`, `Strand`                  | **Where** the element is located: molecule, coordinates, and strand                                    |
| `Element symbol`                                        | Gene symbol. For point mutations: gene + mutation (e.g., `gyrA_T86A`)                                  |
| `Element name`                                          | Full name                                                                                              |
| `Scope`                                                 | `core` (highly curated AMR genes) or `plus` (added with `--plus`, with effects not always predictable) |
| `Type`                                                  | `AMR`, `STRESS`, or `VIRULENCE`                                                                        |
| `Subtype`                                               | More specific category (`AMR`, `POINT`, `BIOCIDE`, `METAL`...)                                         |
| `Class`, `Subclass`                                     | Antibiotic class (and subclass) to which the gene contributes                                          |
| `Method`                                                | **How** it was identified and with what quality (see the next table)                                   |
| `Target length`, `Reference sequence length`            | Query and reference lengths                                                                            |
| `% Coverage of reference`                               | Percentage of the reference covered                                                                    |
| `% Identity to reference`                               | Percentage identity to the reference                                                                   |
| `Alignment length`                                      | Alignment length                                                                                       |
| `Closest reference accession`, `Closest reference name` | Closest reference in the database                                                                      |
| `HMM accession`, `HMM description`                      | Associated HMM, if available                                                                           |

### The `Method` column

| Value                | Meaning                                                                                  |
| -------------------- | ---------------------------------------------------------------------------------------- |
| `ALLELE`             | 100% identity across 100% of the length to a named allele                                |
| `EXACT`              | 100% identity across 100% of the length to a database protein that is not a named allele |
| `BLAST`              | Alignment > 90% of the length and > 90% identity                                         |
| `PARTIAL`            | Alignment between 50% and 90% of the length, > 90% identity, and not at a contig edge    |
| `PARTIAL_CONTIG_END` | Same as `PARTIAL`, but at a contig edge (likely assembly fragmentation)                  |
| `HMM`                | HMM only; does not meet the BLAST criteria                                               |
| `INTERNAL_STOP`      | Internal stop codon (evaluated only with `-n`)                                           |
| `POINT`              | Point mutation                                                                           |

The suffixes **`P`**, **`X`**, and **`N`** indicate whether the hit was obtained using **protein**, **nucleotide translation (BLASTX)**, or **nucleotide** sequences (non-coding mutations only).

### View the table in a readable format

```bash
# Full table
column -t -s$'\t' results/amrfinder_combined.tsv | less -S

# Select only some columns by name
awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}
            {print $h["Contig id"],$h["Element symbol"],$h["Class"],$h["Method"]}' \
    results/amrfinder_combined.tsv | column -t

# Number of elements per contig (chromosome versus plasmids)
awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}
            {n[$h["Contig id"]]++} END{for(c in n) print c, n[c]}' \
    results/amrfinder_combined.tsv
```

### How to interpret the results

- **Filter by `Scope` and `Type`:** `core`/`AMR` is most relevant to resistance; `plus` includes elements that may not affect the phenotype.
- **Prioritize `ALLELE`, `EXACT`, and `BLAST`:** these are complete hits. `PARTIAL` and `INTERNAL_STOP` indicate incomplete or potentially non-functional genes.
- **Check `Contig id`:** in a closed genome, this shows whether a resistance gene is on the chromosome or a plasmid.
- **Genes spanning the origin of a circular contig:** AMRFinderPlus does not recognize circular contigs, so a gene in that position may appear only as a fragment.
- **Genotype is different from phenotype:** the presence of a gene does not imply clinical resistance.
- **Point mutations:** these appear only with `-O` and for curated organisms; *E. faecium* is curated.

---

## 6. Common problems

| Problem                                    | Cause and solution                                                                                                     |
| ------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------- |
| `Protein id "..." is not in the .gff-file` | Protein FASTA identifiers do not match the GFF. Use `-a bakta` or run with `-n` only                                   |
| No point mutations appear                  | `-O Enterococcus_faecium` is missing                                                                                   |
| The database cannot be found               | Run `amrfinder -u`                                                                                                     |
| Error caused by `.fna` contig identifiers  | `makeblastdb` does not accept identifiers that start with `?`, contain `,,` or `\t`, or end with `;`, `~`, `,`, or `.` |
| Installation fails on Mac ARM              | Bioconda does not have BLAST for `osx-arm64`; follow the wiki                                                          |

---

## 7. Citation

When using AMRFinderPlus, cite:

> Feldgarden M, Brover V, Gonzalez-Escalona N, et al. *AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence.* Sci Rep. 2021;11(1):12728. doi:10.1038/s41598-021-91456-0

Also report the **software and database versions** (`amrfinder -V`).

Repository: <https://github.com/ncbi/amr> · Documentation: <https://github.com/ncbi/amr/wiki>

---

**Verify before the class (run the complete workflow once):**

- [ ] That `-a bakta` works with this genome's `.faa`, `.gff3`, and `.fna` files (combined mode).
- [ ] The actual TSV column names (with and without `--name`); the tables in section 5 and the `awk` commands depend on them.
- [ ] That `amrfinder -l` includes `Enterococcus_faecium`.
- [ ] Which genes and mutations appear in this strain and on which contigs (chromosome or plasmids).
- [ ] The software and database versions used (`amrfinder -V`).
- [ ] How long `amrfinder -u` takes and whether internet access is available in the classroom.
- [ ] The SPAdes example in section 4.4 (it is not part of AMRFinderPlus; adjust if using a different assembler).
