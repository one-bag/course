# MOB-suite: plasmid reconstruction and typing in a closed *Enterococcus faecium* genome

**Practical 2 · Bioinformatics course**

Practical guide to reconstructing and typing the plasmids in a given closed genome with **MOB-suite**, and understanding what each tool, option, and output file does.

---

## Contents
- [MOB-suite: plasmid reconstruction and typing in a closed *Enterococcus faecium* genome](#mob-suite-plasmid-reconstruction-and-typing-in-a-closed-enterococcus-faecium-genome)
  - [Contents](#contents)
  - [1. What is MOB-suite?](#1-what-is-mob-suite)
  - [2. Key concepts](#2-key-concepts)
  - [3. MOB-suite vs. PlasmidFinder](#3-mob-suite-vs-plasmidfinder)
  - [4. Input](#4-input)
  - [5. Recommended installation (without Docker)](#5-recommended-installation-without-docker)
  - [6. MOB-suite database initialization (`mob_init`)](#6-mob-suite-database-initialization-mob_init)
  - [7. Practical workflow](#7-practical-workflow)
    - [7.0 Working directory structure](#70-working-directory-structure)
    - [7.1 Inspect the input](#71-inspect-the-input)
    - [7.2 Reconstruct and type plasmids with `mob_recon`](#72-reconstruct-and-type-plasmids-with-mob_recon)
    - [7.3 Type isolated plasmids with `mob_typer`](#73-type-isolated-plasmids-with-mob_typer)
    - [7.4 (Optional) See why a complete genome should not be typed with `mob_typer`](#74-optional-see-why-a-complete-genome-should-not-be-typed-with-mob_typer)
  - [8. Options reference](#8-options-reference)
    - [8.1 `mob_recon`](#81-mob_recon)
    - [8.2 `mob_typer`](#82-mob_typer)
    - [8.3 `mob_init`](#83-mob_init)
    - [8.4 `mob_cluster` (outside the scope of this practical)](#84-mob_cluster-outside-the-scope-of-this-practical)
  - [9. Detailed output](#9-detailed-output)
    - [9.1 `mob_recon` files](#91-mob_recon-files)
    - [9.2 `contig_report.txt`](#92-contig_reporttxt)
    - [9.3 `mobtyper_results.txt` (and `mob_typer --out_file` files)](#93-mobtyper_resultstxt-and-mob_typer---out_file-files)
    - [9.4 `mge.report.txt`](#94-mgereporttxt)
    - [9.5 Biomarker BLAST reports](#95-biomarker-blast-reports)
  - [10. Interpreting results for this genome](#10-interpreting-results-for-this-genome)
  - [11. Common issues](#11-common-issues)
  - [12. Citation and references](#12-citation-and-references)

---

## 1. What is MOB-suite?

MOB-suite is a modular set of tools for **typing and reconstructing plasmids from whole-genome sequencing (WGS) assemblies**. It works with draft assemblies and closed genomes, and is independent of the assembler used.

| Tool            | What it does                                                                                                                           | Used in this practical?                        |
| --------------- | -------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| **`mob_recon`** | Separates a genome's contigs into **chromosome** and **plasmids**, groups plasmid contigs into individual plasmids, and types each one | **Yes (main tool)**                            |
| **`mob_typer`** | Types **already isolated plasmids**: replicon, relaxase, MPF, oriT, predicted mobility, and host range                                 | **Yes** (on plasmids extracted by `mob_recon`) |
| `mob_init`      | Downloads and initializes the databases                                                                                                | Yes (once, before starting)                    |
| `mob_cluster`   | Builds or updates the reference plasmid databases (clusters)                                                                           | No (only for maintaining custom databases)     |

**How does it work internally?**

1. **Biomarker typing (BLAST):** searches the sequences for replication genes (*rep*), relaxases (MOB), mating-pair formation genes (MPF), and origins of transfer (*oriT*).
2. **Comparison with reference plasmids (Mash):** estimates the genomic distance between each plasmid and a database of complete plasmids, then assigns a **cluster ID** (an approximation of plasmid operational taxonomic units).
3. **Reconstruction (`mob_recon` only):** assigns each contig to the chromosome or a plasmid group by combining markers, the nearest database neighbor, and chromosome sequence depletion.

---

## 2. Key concepts

| Concept                           | Meaning                                                                                                                                                                                                                             |
| --------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Replicon (*rep*)**              | Gene/region that allows the plasmid to replicate. It defines the incompatibility group. This is what we detected with PlasmidFinder in Practical 1.                                                                                 |
| **Relaxase (MOB)**                | Enzyme that nicks the plasmid at the *oriT* to initiate conjugative transfer. Relaxases are classified into families (MOBF, MOBP, MOBQ, MOBH, etc.).                                                                                |
| **MPF (*mating-pair formation*)** | Type IV secretion system that forms the conjugation channel between two cells.                                                                                                                                                      |
| **oriT**                          | Origin of transfer: the sequence where the relaxase acts.                                                                                                                                                                           |
| **Predicted mobility**            | `conjugative`, `mobilizable`, or `non-mobilizable`. Inferred from which transfer elements are present (usual criterion: *conjugative* = relaxase + MPF; *mobilizable* = relaxase or oriT without MPF; *non-mobilizable* = neither). |
| **MOB-suite cluster**             | Group of highly similar plasmids based on Mash distance. There is a primary and a secondary cluster.                                                                                                                                |
| **`novel_<md5>`**                 | Name assigned to a reconstructed plasmid that **exceeds the Mash distance** for the primary cluster; in other words, it is not sufficiently similar to any plasmid in the database.                                                 |
| **Host range**                    | Taxon within which the plasmid is expected to persist stably, based on the database and published literature.                                                                                                                       |

---

## 3. MOB-suite vs. PlasmidFinder

|                                               | PlasmidFinder (Practical 1)         | MOB-suite (Practical 2)                                                           |
| --------------------------------------------- | ----------------------------------- | --------------------------------------------------------------------------------- |
| Question answered                             | Which replicons are in my sequence? | Which contigs are plasmids, how many plasmids are there, and what types are they? |
| Replicons                                     | Yes                                 | Yes                                                                               |
| Relaxase, MPF, oriT                           | No                                  | Yes                                                                               |
| Mobility prediction                           | No                                  | Yes                                                                               |
| Separates chromosome and plasmids             | No (only reports the hit position)  | Yes (`mob_recon`)                                                                 |
| Groups contigs into individual plasmids       | No                                  | Yes                                                                               |
| Nomenclature by overall similarity (clusters) | No                                  | Yes                                                                               |
| Host range                                    | No                                  | Yes                                                                               |

In the original 2018 paper, MOB-recon identified plasmid-derived contigs with 95% sensitivity and 88% specificity, compared with 50% sensitivity and 99% specificity for PlasmidFinder (in draft assemblies). This compares the methods in that paper; it is not a guarantee for every genome.

---

## 4. Input

MOB-suite accepts **nucleotide FASTA**. Of the files generated by Bakta:

| File             | Usable? | Reason                              |
| ---------------- | ------- | ----------------------------------- |
| **`.fna`**       | **Yes** | Genome nucleotide sequences (FASTA) |
| `.faa`           | No      | Contains proteins                   |
| `.gbff`, `.gff3` | No      | Annotation files, not FASTA         |

Input example file for this practical: `GCF_000250945.2_ASM25094v2.fna`

This is a **closed genome**: it contains **5 sequences** (1 chromosome + 4 plasmids), each in a separate FASTA record. This determines which tool to use (see Sections 7 and 8). We can also use *short-read* or *long-read* data, though it first needs to be assembled into draft genomes and the resulting accuracy is lower.

---

## 5. Recommended installation (without Docker)

As in Practical 1, use **conda/mamba with Bioconda**. The `mob_suite` package has many dependencies with version constraints (Python, pandas, numpy, BLAST+, Mash, etc.), which conda resolves automatically. The reference version on Bioconda is **3.1.9**.

> **Operating system:** Linux or macOS. On Windows, use WSL2 (Ubuntu).

If you do not have mamba, you can use it by installing [Miniforge](https://github.com/conda-forge/miniforge) and restart the terminal.

```bash
conda create -n mobsuite -c conda-forge -c bioconda mob_suite
conda activate mobsuite
```

- `-n mobsuite`: name of the isolated environment.
- `-c conda-forge -c bioconda`: channels from which the packages are downloaded.

Check the installation:

```bash
mob_recon --version
mob_recon --help
mob_typer --help
```

> **Alternatives:** `pip3 install mob_suite` (BLAST+ and Mash must be installed separately; not recommended) or Docker/Singularity images (BioContainers and Docker Hub `kbessonov/mob_suite`). These are not needed for this practical.

---

## 6. MOB-suite database initialization (`mob_init`)

MOB-suite depends on databases that are **too large to host on GitHub**. Download and initialize them, build the BLAST indexes, and generate the Mash *sketches* with:

```bash
WORK_DIR=~/course/users/your-folder/work
mkdir -p $WORK_DIR
cd $WORK_DIR
mob_init
```

If you want to initialize the databases in a specific directory, use the `-d` option:

```bash
# You don't need to create the output database directory.
mob_init -d /path/to/database_mob_suite
```

**Note:** We need to specify the custom database directory in the `mob_recon` and `mob_typer` commands. The following examples will be run using the default path by `mob_init`.

- If you **do not** run `mob_init`, the first time you run `mob_recon` or `mob_typer` the databases are downloaded and initialized automatically, but **the first run will take a long time** (depending on the connection and computer).
- **Recommendation for the class:** run `mob_init` **before** the session, or distribute the already downloaded databases.
- Manual download (`data.tar.gz`): <https://zenodo.org/records/10304948/files/data.tar.gz?download=1>
- `mob_init` has an option to initialize the databases in a non-default directory (`mob_init --help`). We can use `-d` to specify the database directory. 

---

## 7. Practical workflow

### 7.0 Working directory structure

```bash
# We create results directory.
mkdir -p $WORK_DIR/results
```

### 7.1 Inspect the input

Check that there are 5 sequences and determine the length of each:

```bash
GENOME=path/to/GCF_000250945.2_ASM25094v2.fna
# Check the sequences in the genome.
grep '^>' $GENOME
# Determine the length of each sequence.
awk '/^>/{if(n) print n"\t"l; n=$1; l=0; next} {l+=length($0)} END{print n"\t"l}' $GENOME
```

> **Note:** The chromosome will be by far the longest sequence. The plasmid lengths will later be compared with the `--max_contig_size` and `--max_plasmid_size` limits (Section 9).

### 7.2 Reconstruct and type plasmids with `mob_recon`

```bash
cd $WORK_DIR
mob_recon \
    --infile $GENOME \
    --outdir results/mob_recon \
    --num_threads 4
```

- `--infile`: input genome (`.fna`).
- `--outdir`: output directory.
- `--num_threads`: number of CPU threads. Increasing the number of threads can speed up the analysis, but it also increases the memory usage.

**You do not need to request typing explicitly:** `mob_recon` automatically runs MOB-typer on every plasmid it reconstructs. (Some older documentation examples use `-t`/`--run_typer`; this is not needed in current versions.)

We will not show the output here, but you can inspect it:

```bash
ls results/mob_recon
```
Expected files include `biomarkers.blast.txt`, `chromosome.fasta`, `contig_report.txt`, `mge.report.txt`, `mobtyper_results.txt` and `plasmid_*.fasta` (one per plasmid) (see Section 10).

### 7.3 Type isolated plasmids with `mob_typer`

`mob_typer` is designed for **already isolated plasmids**, not complete genomes. We will use the plasmids extracted by `mob_recon`:

```bash
# One plasmid (the first in the list).
PLASMID1=$(ls results/mob_recon/plasmid_*.fasta | head -n 1)

# All plasmids in a single file, with its own headers.
cat results/mob_recon/plasmid_*.fasta > results/all_plasmids.fasta
```

We will choose option **C**, but you can run all of them and study their outputs. Four runs illustrating the behavior of `--multi`:

```bash
cd $WORK_DIR

# A) One plasmid, default mode.
mob_typer --infile $PLASMID1 \
          --out_file results/typer_A_one_plasmid.txt

# B) Four plasmids together WITHOUT --multi (they are treated as one fragmented plasmid).
mob_typer --infile results/all_plasmids.fasta \
          --out_file results/typer_B_4_plasmids_no_multi.txt

# C) Four plasmids together WITH --multi (one per sequence).
mob_typer --multi \
          --infile results/all_plasmids.fasta \
          --out_file results/typer_C_4_plasmids_with_multi.txt

# D) One plasmid WITH --multi (same result as A with minimal identifier changes).
mob_typer --multi \
          --infile $PLASMID1 \
          --out_file results/typer_D_one_plasmid_with_multi.txt
```

### 7.4 (Optional) See why a complete genome should not be typed with `mob_typer`

```bash
# $GENOME contains both, the chromosome and the plasmid sequences.
mob_typer --infile $GENOME --out_file results/typer_genome_no_multi.txt
mob_typer --multi --infile $GENOME --out_file results/typer_genome_with_multi.txt
```

**Note:** Without `--multi`, the chromosome and plasmids are treated as **one giant "plasmid"**. With `--multi`, as many rows are produced as there are plasmids, but the **chromosome is typed as if it were a plasmid**, so it will be wrongly assigned a cluster, plasmid type, mobility category, and other attributes typical of plasmids. The correct tool for a complete genome is `mob_recon`.

---

## 8. Options reference

> Default values listed below are verified against **MOB-suite 3.1.9** (`mob_recon --help` and `mob_typer --help`).
> 
### 8.1 `mob_recon`

**Input and output**

| Option                | Description                                      |
| --------------------- | ------------------------------------------------ |
| `-h`, `--help`        | Show the help message                            |
| `-i`, `--infile`      | Input FASTA (genome or assembly)                 |
| `-o`, `--outdir`      | Output directory                                 |
| `-n`, `--num_threads` | Number of threads                                |
| `-s`, `--sample_id`   | Sample ID in reports (defaults to the file name) |
| `-f`, `--force`       | Overwrite the output directory if it exists      |
| `-k`, `--keep_tmp`    | Keep temporary files                             |
| `--debug`             | Detailed debugging output                        |
| `-V`, `--version`     | Installed version                                |

**Filters and plasmid detection**

| Option                            | Description                                                                                                                                         | Default   |
| --------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- | --------- |
| `--min_length`                    | Minimum contig length for classification                                                                                                            | 1000 bp   |
| `--max_contig_size`               | Maximum contig size to be considered a plasmid                                                                                                      | 450000 bp |
| `--max_plasmid_size`              | Maximum size of a reconstructed plasmid                                                                                                             | 450000 bp |
| `-u`, `--unicycler_contigs`       | Reads circularity information from the headers of an **Unicycler** assembly (without modifying it)                                                  | disabled  |
| `-c`, `--run_overhang`            | Detects circular contigs (possible plasmids) using assembly overlaps (*overhangs*)                                                                  | disabled  |
| `-b`, `--filter_db`               | Custom FASTA of sequences to ignore during plasmid reconstruction (use with caution and knowledge of the organism)                                  | none      |
| `-g`, `--genome_filter_db_prefix` | Collection of closed chromosomes; Mash identifies related genomes and limits the BLAST search to those chromosomes (automatic chromosome depletion) | none      |

> The values for `--max_contig_size` and `--max_plasmid_size` have changed between versions (previously 310000 and 350000). A plasmid larger than the limit will not be classified as a plasmid.

**Biomarker and database-comparison thresholds**

| Option                                                                     | Description                                                                     | Default                                   |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------- | ----------------------------------------- |
| `--min_rep_ident`, `--min_mob_ident`, `--min_con_ident`, `--min_rpp_ident` | Minimum identity (%) for replicons, relaxases, contigs, and repetitive elements | 80                                        |
| `--min_rep_cov`, `--min_mob_cov`                                           | Minimum query coverage (%) for replicons and relaxases                          | 80                                        |
| `--min_con_cov`                                                            | Minimum contig coverage (%) by the plasmid database                             | 60                                        |
| `--min_rep_evalue`, `--min_mob_evalue`, `--min_con_evalue`                 | Maximum BLAST E-value (replicons, relaxases, contigs)                           | 0.00001 (`1e-05`) (relaxases and contigs) |
| `--min_overlap`                                                            | Minimum overlap between hits                                                    | 10 bp                                     |
| `--primary_cluster_dist`, `--secondary_cluster_dist`                       | Mash distance for assigning the primary/secondary cluster                       | 0,06 / 0.025                              |

**Custom databases**

| Option                                                                    | Description                                                                                         |
| ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `--plasmid_db`, `-m` / `--plasmid_meta`, `--plasmid_mash_db`              | Reference plasmid database, its cluster metadata, and its companion Mash sketch                     |
| `--plasmid_replicons`, `--plasmid_mob`, `--plasmid_mpf`, `--plasmid_orit` | Replicon, relaxase, mate-pair formation (MPF), and *oriT* databases (all include built-in defaults) |
| `-d`, `--database_directory`                                              | Directory for MOB-custom databases (downloads default databases automatically if not present)       |

### 8.2 `mob_typer`

| Option                                                            | Description                                                                                                             |
| ----------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| `-i`, `--infile`                                                  | FASTA with **one** or multiple plasmids                                                                                 |
| `-o`, `--out_file`                                                | Results report file                                                                                                     |
| `-x`, `--multi`                                                   | Treats each sequence as an independent plasmid                                                                          |
| `-g`, `--mge_report_file`                                         | Generates a mobile genetic element (MGE) report. `mob_recon` generates it by default; `mob_typer` requires this option. |
| `--biomarker_report_file`                                         | Output file for biomarker BLAST results *(optional)*                                                                    |
| `-n`, `--num_threads`                                             | Number of threads (default: 1)                                                                                          |
| `-s`, `--sample_id`, `-k`, `--keep_tmp`                           | Same as for `mob_recon` (note: `--force` is not available in `mob_typer`)                                               |
| `--min_*_ident`, `--min_*_cov`, `--min_*_evalue`, `--min_overlap` | Same thresholds as for `mob_recon`, except `--min_con_cov` (default: 70) and `--min_length` (default: 500 bp)           |
| `--plasmid_*`, `-d` / `--database_directory`                      | Same custom databases as for `mob_recon`, except `--plasmid_db` (not used by `mob_typer`)                               |

### 8.3 `mob_init`

| Usage                                        | Description                                                                         |
| -------------------------------------------- | ----------------------------------------------------------------------------------- |
| `mob_init`                                   | Downloads the databases, generates Mash *sketches*, and creates the BLAST databases |
| `mob_init -d <dir>` (`--database_directory`) | Initializes the databases in an alternative directory                               |

### 8.4 `mob_cluster` (outside the scope of this practical)

Only for building or updating plasmid databases; use it only with **closed, high-quality plasmids**, because poor-quality data can seriously impair `mob_recon`.

| Mode                   | Purpose                               |
| ---------------------- | ------------------------------------- |
| `-m` / `--mode build`  | Build a new database                  |
| `-m` / `--mode update` | Add sequences to an existing database |

---

## 9. Detailed output

### 9.1 `mob_recon` files

| File                   | Contents                                                                                              |
| ---------------------- | ----------------------------------------------------------------------------------------------------- |
| `biomarkers.blast.txt` | BLAST results for biomarkers in the chromosome and plasmids                                           |
| `chromosome.fasta`     | FASTA containing all contigs assigned to the chromosome                                               |
| `contig_report.txt`    | Assignment of **each contig** to the chromosome or a plasmid group                                    |
| `mge.report.txt`       | BLAST hits for mobile/repetitive genetic elements (IS, Tn, etc.) in both chromosome and plasmids      |
| `mobtyper_results.txt` | Aggregated MOB-typer report for **all** identified plasmids                                           |
| `plasmid_<X>.fasta`    | One FASTA per reconstructed plasmid, containing its contigs. `<X>` is the cluster ID or `novel_<md5>` |

If no plasmids are found, **no plasmid files are generated**.
**Curiosity**: If a plasmid is found, it will be included in the output. Also, a plasmid may be integrated into the chromosome.

### 9.2 `contig_report.txt`

| Field                                            | Description                                                                                                                    |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------ |
| `sample_id`                                      | Sample ID (defaults to the file name)                                                                                          |
| `molecule_type`                                  | `plasmid` or `chromosome`                                                                                                      |
| `primary_cluster_id`, `secondary_cluster_id`     | Primary and secondary clusters of the nearest neighbor (`-` for chromosome)                                                    |
| `contig_id`                                      | FASTA header identifying the contig                                                                                            |
| `size`, `gc`, `md5`                              | Length (bp), GC content (0–1 fraction), and MD5 hash                                                                           |
| `circularity_status`                             | `circular`, `incomplete`, or `not tested`, depending on parameters                                                             |
| `rep_type(s)`, `rep_type_accession(s)`           | Replicon(s) and reference accession(s)                                                                                         |
| `relaxase_type(s)`, `relaxase_type_accession(s)` | Relaxase(s) and accession(s)                                                                                                   |
| `mpf_type`, `mpf_type_accession(s)`              | MPF type and accession(s)                                                                                                      |
| `orit_type(s)`, `orit_accession(s)`              | oriT type(s) and accession(s)                                                                                                  |
| `predicted_mobility`                             | `conjugative`, `mobilizable`, or `non-mobilizable` (usually `-` here, as it is reported per plasmid in `mobtyper_results.txt`) |
| `mash_nearest_neighbor`                          | Accession of the closest plasmid in the database                                                                               |
| `mash_neighbor_distance`                         | Mash distance to that plasmid                                                                                                  |
| `mash_neighbor_identification`                   | Host taxonomy of that plasmid                                                                                                  |
| `repetitive_dna_id`, `repetitive_dna_type`       | ID and class of the detected repetitive element                                                                                |
| `filtering_reason`                               | Reason why a contig with plasmid markers was excluded from plasmid reconstruction (e.g., `repetitve element`)                  |

> Note: The table in the official documentation omits `contig_id` and `filtering_reason`, but both columns are present in `contig_report.txt` (verify with `head -1 contig_report.txt`).

### 9.3 `mobtyper_results.txt` (and `mob_typer --out_file` files)

One row per plasmid (or per sequence with `--multi`):

| Field                                                                             | Description                                                                       |
| --------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| `sample_id`                                                                       | Sample ID (in `mob_recon`, includes the plasmid cluster ID: `<sample>:<cluster>`) |
| `num_contigs`                                                                     | Number of sequences making up the plasmid                                         |
| `size`, `gc`, `md5`                                                               | Length (bp), GC content (0–1 fraction), and MD5 hash                              |
| `rep_type(s)`, `relaxase_type(s)`, `mpf_type`, `orit_type(s)` (and accessions)    | Detected biomarkers                                                               |
| `predicted_mobility`                                                              | `conjugative`, `mobilizable`, or `non-mobilizable`                                |
| `mash_nearest_neighbor`, `mash_neighbor_distance`, `mash_neighbor_identification` | Nearest database neighbor, distance, and host                                     |
| `primary_cluster_id`, `secondary_cluster_id`                                      | Assigned clusters                                                                 |
| `predicted_host_range_overall_rank` / `_name`                                     | Taxonomic range combining the observed host and information in the literature     |
| `observed_host_range_ncbi_rank` / `_name`                                         | MOB-suite database plasmid host-range convergence                                 |
| `reported_host_range_lit_rank` / `_name`                                          | Convergence of host ranges reported in the literature                             |
| `associated_pmid(s)`                                                              | Associated PubMed IDs                                                             |

### 9.4 `mge.report.txt`

One BLAST hit per row, with context for the contig containing it:

| Field group                                                                                                  | Description                                                                                   |
| ------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------- |
| `sample_id`, `molecule_type`, `primary_cluster_id`, `secondary_cluster_id`, `contig_id`, `size`, `gc`, `md5` | Contig identification (cluster IDs are left blank for chromosome contigs)                     |
| `mge_id`, `mge_acs`, `mge_type`, `mge_subtype`, `mge_length`                                                 | Element identification and classification (includes IS elements, transposons, and rRNA genes) |
| `mge_start`, `mge_end`, `contig_start`, `contig_end`, `length`, `sstrand`                                    | HSP coordinates and strand                                                                    |
| `qcovhsp`, `pident`, `evalue`, `bitscore`                                                                    | Coverage, identity, E-value, and bit score                                                    |

> The documentation itself describes MGE detection as a **very simple implementation** (based on `repetitive.dna.fas`) that will be improved over time.

### 9.5 Biomarker BLAST reports

The documentation describes the BLAST report format with the standard columns `qseqid, sseqid, qlen, slen, qstart, qend, sstart, send, length, mismatch, pident, qcovhsp, qcovs, sstrand, evalue, bitscore`. These intermediate files are retained in the temporary/analysis directories when `-k` / `--keep_tmp` is used (in `mob_recon` and `mob_typer`); in `mob_typer`, the biomarker BLAST report can also be written directly to a file with `--biomarker_report_file`.

---

## 10. Interpreting results for this genome

**Basic checks**

1. **Were all molecules recovered?** `contig_report.txt` should show 1 chromosome and all plasmids (`molecule_type`). If fewer plasmids than expected are reported, see *Common issues*.
2. **Lengths:** compare the `size` of each plasmid with the table obtained in Section 7.1.
3. **Number of `plasmid_*.fasta` files:** this should match the number of reconstructed plasmids.

**Key columns for each plasmid**

- **`rep_type(s)`** > replicon group. Compare it with PlasmidFinder.
- **`relaxase_type(s)`, `mpf_type`, `orit_type(s)`** > transfer capability.
- **`predicted_mobility`** > *Conjugative*, *Mobilizable*, or *Non-mobilizable*. A plasmid with no transfer markers is predicted to be non-mobilizable, which **does not mean that it is immobile in nature**; it only means that no known markers were found.
- **`mash_nearest_neighbor` and `mash_neighbor_distance`** > a smaller distance means greater similarity to a known plasmid.
- **Name `novel_<md5>`** > plasmid not similar to those in the database. This name changes if the sequence changes, so **do not use it as an identifier in downstream analyses**.
- **`circularity_status`** > in a closed genome, we expect circular molecules, but `mob_recon` reports circularity only if it was tested (`-u` with Unicycler assemblies or `--run_overhang`). A closed NCBI assembly was not necessarily generated with Unicycler, so `not tested` or `incomplete` is normal; it does not mean that the plasmid is not closed.

---

## 11. Common issues

| Issue                                                     | Possible cause and solution                                                                                                          |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| The first run takes a very long time                      | The databases are being downloaded and initialized. Run `mob_init` beforehand.                                                       |
| Database download fails                                   | Network issue or access blocked. Download `data.tar.gz` manually (Section 6).                                                        |
| "Output directory already exists" or similar              | Choose a different directory or use `-f` / `--force` (in `mob_recon`).                                                               |
| `mob_typer` returns **only 1 row** for several plasmids   | `--multi` was not specified.                                                                                                         |
| `mob_typer --multi` returns **many rows** for one plasmid | The plasmid is split across multiple contigs; remove `--multi`.                                                                      |
| A plasmid is classified as chromosome                     | No markers or close neighbor, or size exceeds `--max_contig_size`/`--max_plasmid_size`. Check lengths with the `awk` command in 7.1. |
| No `plasmid_*.fasta` file is generated                    | No plasmids were found; the plasmid may be integrated into the chromosome.                                                           |
| Plasmids are named `novel_...`                            | See Section 10; this is not an error.                                                                                                |

---

## 12. Citation and references

If you use MOB-suite, cite:

1. Robertson J, Nash JHE. *MOB-suite: software tools for clustering, reconstruction and typing of plasmids from draft assemblies.* Microb Genom. 2018;4(8):e000206. doi:10.1099/mgen.0.000206
2. Robertson J, et al. *Universal whole-sequence-based plasmid typing and its utility to prediction of host range and epidemiological surveillance.* Microb Genom. 2020;6(10):mgen000435. doi:10.1099/mgen.0.000435

Repository: <https://github.com/phac-nml/mob-suite> · Bioconda: <https://anaconda.org/bioconda/mob_suite> · License: Apache 2.0

---

**Verify before the class (run the complete workflow once):**

- [ ] Check whether any plasmid exceeds `--max_contig_size`/`--max_plasmid_size` or is classified as chromosome.
- [ ] Check the actual `circularity_status` value for a closed NCBI genome.
    > For a closed genome downloaded directly from NCBI (in standard FASTA format), the `circularity_status` value returned by `mob_recon` (in `contig_report.txt`) is incomplete (not circular).
  
**Topics for class discussion**

- A plasmid with no known markers or close database neighbor may end up classified as **chromosome**.
  > "A cryptic or highly divergent plasmid (with no homologs in NCBI or canonical markers) will remain hidden in chromosome.fasta."
- How MOB-suite and PlasmidFinder replicon results compare.
- The effect of `--multi` on the number of rows and reported size.
- What `mge.report.txt` is used for (IS elements and transposons in the chromosome versus plasmids).
  > This report uses BLAST to locate repetitive sequences and mobile genetic elements (insertion sequences such as ISEnfa3, transposons, and ribosomal operons) in both the chromosome and plasmids. Comparing which IS families or transposons appear simultaneously in the chromosome and plasmids allows inferring intracellular transposition events (e.g., a composite transposon carrying resistance genes jumping from a conjugative plasmid to the chromosome, or cointegrate formation). It allows contrasting the density of mobile elements between the chromosome (typically more stable, except for genomic islands) and plasmids (where IS-rich variable regions usually concentrate).
