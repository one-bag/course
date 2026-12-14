# ResFinder: detecting resistance genes and mutations, and predicting phenotypes, in a closed *Enterococcus faecium* genome

Practical guide for the bioinformatics course. Goal: install ResFinder, run it on **one genome** annotated with Bakta, and interpret the results (acquired genes, point mutations, and predicted phenotypes).

---

## Contents

- [ResFinder: detecting resistance genes and mutations, and predicting phenotypes, in a closed *Enterococcus faecium* genome](#resfinder-detecting-resistance-genes-and-mutations-and-predicting-phenotypes-in-a-closed-enterococcus-faecium-genome)
  - [Contents](#contents)
  - [1. What does ResFinder do?](#1-what-does-resfinder-do)
  - [2. Recommended installation (without Docker)](#2-recommended-installation-without-docker)
    - [2.1 Create the environment](#21-create-the-environment)
    - [2.2 Download and index the databases](#22-download-and-index-the-databases)
    - [2.3 Verify the installation](#23-verify-the-installation)
  - [3. Input](#3-input)
  - [4. Basic usage](#4-basic-usage)
    - [4.0 Preparation](#40-preparation)
    - [4.1 Minimal run (genome only)](#41-minimal-run-genome-only)
    - [4.2 Run with explicit database paths and thresholds](#42-run-with-explicit-database-paths-and-thresholds)
    - [4.3 Optional extras](#43-optional-extras)
    - [4.4 Example with sequencing data (reads)](#44-example-with-sequencing-data-reads)
    - [4.5 Useful options](#45-useful-options)
  - [5. Expected output](#5-expected-output)
    - [Result files](#result-files)
    - [Key tables and their columns](#key-tables-and-their-columns)
    - [View the tables in a readable format](#view-the-tables-in-a-readable-format)
    - [How to interpret the results](#how-to-interpret-the-results)
  - [6. Common problems](#6-common-problems)
  - [7. Citation](#7-citation)
  - [Verify before the class](#verify-before-the-class)

---

## 1. What does ResFinder do?

ResFinder is a tool from the [Center for Genomic Epidemiology](http://www.genomicepidemiology.org/) (DTU, Denmark) that identifies, in whole or partial bacterial DNA sequences:

- **Acquired antimicrobial resistance (AMR) genes**, by comparing the sequence with the **ResFinder database**.
- **Chromosomal point mutations** associated with resistance, using the **PointFinder database** (only for supported species, and only when the species is given with `-s`).
- **Predicted phenotypes** (*in silico* antibiogram): each gene or mutation is linked to the antimicrobials it affects, and for some species a **species-specific panel** shows only the clinically relevant antimicrobials.
- Optionally, **disinfectant resistance genes** (DisinFinder database).

It can analyse both **assemblies** (FASTA, aligned with BLAST) and **raw reads** (FASTQ, aligned with KMA).

*E. faecium* is a supported species: it has a **PointFinder database** (with mutations for ampicillin and ciprofloxacin resistance) and a **species panel**.

**What it does not do:**

- **It does not detect plasmids.** It reports genes and mutations, not replicons. However, in a closed genome, the `Contig` column in the results shows **which molecule** (chromosome or plasmid) each gene is on.
- **It does not measure resistance.** The phenotype is a *prediction* from the genotype. The presence of a gene does not guarantee resistance, and the absence of hits does not guarantee susceptibility.
- **It does not cover every resistance mechanism.** Some mechanisms are not in the databases, and the original validation reported poor accuracy for some antimicrobials (for example linezolid). Interpret predictions with care.

---

## 2. Recommended installation (without Docker)

ResFinder consists of an **application** (a Python package) and **databases** (separate repositories). It also needs two alignment programs: **BLAST** (for assemblies) and **KMA** (for reads). We install everything in an isolated conda environment. A Docker image exists, but it is **not needed** for this exercise.

> **Operating system:** Linux or macOS. On Windows, use WSL2 (Ubuntu).

If you do not have conda, install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Miniforge](https://github.com/conda-forge/miniforge) and restart the terminal.

### 2.1 Create the environment

```bash
conda create -y -c conda-forge -c bioconda -n resfinder python=3.11 blast kma git pip
conda activate resfinder
```

- `-n resfinder`: name of the isolated environment.
- `python=3.11`: ResFinder requires Python 3.10 or later.
- `blast`, `kma`: the alignment programs used by ResFinder.
- `git`: needed to download the databases.
- `pip`: needed to install ResFinder itself.

Then, you can install ResFinder with `pip`:

```bash
python -m pip install resfinder
```

The developers recommend installing with `pip` (and not cloning the code repository), because it installs a tested release.

### 2.2 Download and index the databases

```bash
mkdir -p ~/course/users/your-folder/databases
cd ~/course/users/your-folder/databases

git clone https://bitbucket.org/genomicepidemiology/resfinder_db/
git clone https://bitbucket.org/genomicepidemiology/pointfinder_db/
git clone https://bitbucket.org/genomicepidemiology/disinfinder_db/ # optional: only for --disinfectant

# Index the databases with KMA (needed to analyse reads)
for db in resfinder_db pointfinder_db disinfinder_db; do
    (cd $db && python3 INSTALL.py kma_index)
done
```

- `resfinder_db`: acquired resistance genes and the gene-to-phenotype tables.
- `pointfinder_db`: point mutations, one folder per species (includes `enterococcus_faecium`).
- Indexing is only required for **reads** (KMA). Assemblies are analysed with BLAST and do not need the index.

ResFinder needs to know where the databases are. Either set these variables or pass the paths with options (section 4.2):

```bash
export CGE_RESFINDER_RESGENE_DB=~/course/users/your-folder/databases/resfinder_db
export CGE_RESFINDER_RESPOINT_DB=~/course/users/your-folder/databases/pointfinder_db
export CGE_DISINFINDER_DB=~/course/users/your-folder/databases/disinfinder_db
```

> These variables are **temporary**: they must be set again in every new terminal. Otherwise ResFinder stops with the error `Could not locate ResFinder database path`. To keep them, add the three lines to `~/.bashrc` (or `~/.zshrc`).

### 2.3 Verify the installation

```bash
python -m resfinder -h # all options
python -m resfinder -v # software version
blastn -version | head -1
kma -v
# Check the databases are present and indexed for Enterococcus faecium:
ls $CGE_RESFINDER_RESPOINT_DB | grep -i enterococcus # species available for point mutations
ls $CGE_DISINFINDER_DB | grep -i disinfectant # species available for disinfectant resistance
cd ~/course/users/your-folder/databases/resfinder_db && git log -1 --format="%H %cd" # database version (commit and date)
```

> **Reproducibility:** when publishing results, report the ResFinder **version** and the **database versions** (commit or date of each repository).

---

## 3. Input

ResFinder accepts two types of input:

| Input                | Option | Alignment tool | Contents                                        |
| -------------------- | ------ | -------------- | ----------------------------------------------- |
| **Assembled genome** | `-ifa` | BLAST          | One FASTA file                                  |
| **Sequencing reads** | `-ifq` | KMA            | One FASTQ file (single-end) or two (paired-end) |

For Bakta files:

| Bakta file | Option | Contents                       | Used?                 |
| ---------- | ------ | ------------------------------ | --------------------- |
| **`.fna`** | `-ifa` | Assembled genome (nucleotides) | **Yes (recommended)** |
| `.faa`     | —      | Annotated proteins             | No                    |
| `.gff3`    | —      | Protein coordinates            | No                    |
| `.gbff`    | —      | GenBank annotated genome       | No                    |

ResFinder searches the nucleotide sequence itself, so the Bakta annotation is not used.

**Genome path for this exercise**:

```
path/to/GCF_000250945.2_ASM25094v2.fna
```

**Species:** write the full scientific name between quotation marks (not case sensitive), for example `-s "Enterococcus faecium"`. The species is required to scan point mutations (`--point`) and to get the species-specific phenotype table.

> **Sequencing data (reads):** unlike other tools, ResFinder analyses **raw reads directly**, without assembling them first (see section 4.4).

---

## 4. Basic usage

### 4.0 Preparation

```bash
# Set the working directory and create a results folder.
WORK_DIR=~/course/users/your-folder/work
mkdir -p "$WORK_DIR/results"
cd $WORK_DIR

# Define the path to the Bakta genome file.
FNA=/path/to/GCF_000250945.2_ASM25094v2.fna
# Define a sample name based on the genome file name.
BASE=$(basename $FNA .fna)
```

### 4.1 Minimal run (genome only)

```bash
python -m resfinder \
    -ifa $FNA \
    -s "Enterococcus faecium" \
    --acquired \
    --point \
    -o results/resfinder_$BASE
```

- `-ifa`: genome in FASTA format (`.fna`).
- `-s "Enterococcus faecium"`: species. It selects the PointFinder database and the species-specific antimicrobial panel.
- `--acquired`: searches for **acquired resistance genes**.
- `--point`: searches for **chromosomal point mutations**.
- `-o`: output folder (created if it does not exist).

Without `--acquired` and `--point`, ResFinder does not search for the corresponding results; use both in this exercise.

### 4.2 Run with explicit database paths and thresholds

If the environment variables are not set, pass the database paths directly. You can also change the identity and coverage thresholds:

```bash
python -m resfinder \
    -ifa $FNA \
    -s "Enterococcus faecium" \
    --acquired --point \
    -db_res ~/course/users/your-folder/databases/resfinder_db \
    -db_point ~/course/users/your-folder/databases/pointfinder_db \
    -l 0.6 \
    -t 0.8 \
    -o results/resfinder_${BASE}_thresholds
```

- `-db_res`, `-db_point`: paths to the ResFinder and PointFinder databases.
- `-l` (`--min_cov`): minimum **coverage** of the gene (0-1). Default: 0.60.
- `-t` (`--threshold`): minimum **identity** (0-1). Default: 0.80.
- `-l_p` and `-t_p` set the same thresholds for point mutations (by default, the same values as for genes).

### 4.3 Optional extras

```bash
python -m resfinder \
    -ifa $FNA \
    -s "Enterococcus faecium" \
    --acquired --point \
    --disinfectant \
    --unknown_mut \
    -o results/resfinder_${BASE}_extras
```

- `--disinfectant` (`-d`): also searches for disinfectant resistance genes (needs `disinfinder_db`).
- `--unknown_mut` (`-u`): shows **all** mutations found in the PointFinder genes, even if they are not known to cause resistance.

The result files are **tab-separated** `.txt` files. To open them in a spreadsheet, you can import them directly, or convert the delimiter:

```bash
cd results/resfinder_$BASE
tr '\t' ',' < ResFinder_results_tab.txt > ResFinder_results_tab.csv
tr '\t' ',' < pheno_table_enterococcus_faecium.txt > pheno_table_enterococcus_faecium.csv
```

> Check that no field contains commas (for example, lists of genes), since they would split into extra columns.

### 4.4 Example with sequencing data (reads)

ResFinder does not need an assembly: it aligns the reads directly to the databases with KMA (the databases must be indexed, section 2.3).

```bash
# Paired-end Illumina reads (two files after -ifq)
python -m resfinder \
    -ifq reads_R1.fastq.gz reads_R2.fastq.gz \
    -s "Enterococcus faecium" \
    --acquired --point \
    -o results/resfinder_reads
```

- One file after `-ifq`: ResFinder assumes **single-end** reads. Two files: **paired-end**.
- For Oxford Nanopore data, add `--nanopore`.

> Results from reads and from the assembly of the same strain may differ slightly (for example, in gene coverage or in genes present in several copies).

### 4.5 Useful options

| Option                                    | Function                                                                                            |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `-ifa`                                    | Input assembly (FASTA)                                                                              |
| `-ifq`                                    | Input reads (FASTQ): one file (single-end) or two (paired-end)                                      |
| `--nanopore`                              | Reads come from Nanopore sequencing                                                                 |
| `-o`, `--outputPath`                      | Output folder                                                                                       |
| `-s`, `--species`                         | Species (full scientific name, in quotation marks)                                                  |
| `-acq`, `--acquired`                      | Search for acquired resistance genes                                                                |
| `-c`, `--point`                           | Search for chromosomal point mutations                                                              |
| `-d`, `--disinfectant`                    | Search for disinfectant resistance genes                                                            |
| `-l`, `--min_cov`                         | Minimum gene coverage, 0-1 (default 0.60)                                                           |
| `-t`, `--threshold`                       | Minimum gene identity, 0-1 (default 0.80)                                                           |
| `-l_p`, `-t_p`                            | Minimum coverage and identity for point mutations                                                   |
| `-u`, `--unknown_mut`                     | Show all mutations found, even if not known to cause resistance                                     |
| `-g`, `--specific_gene`                   | Search only for the listed genes                                                                    |
| `-ao`, `--acq_overlap`                    | Number of nucleotides that two genes may overlap (default 30)                                       |
| `--ignore_indels`, `--ignore_stop_codons` | Ignore frameshift indels or premature stop codons in PointFinder                                    |
| `--ignore_missing_species`                | Do not stop with an error if the species has no point mutation database (they are silently ignored) |
| `-db_res`, `-db_point`, `-db_disinf`      | Paths to the databases (alternative to the environment variables)                                   |
| `-b`, `-k`                                | Paths to `blastn` and `kma`                                                                         |
| `-j`                                      | Name and folder of the JSON output file                                                             |
| `-v`                                      | Software version                                                                                    |

Get the full list with `python -m resfinder -h`.

---

## 5. Expected output

### Result files

The output folder contains these files:

| File                                | Contents                                                                                                              |
| ----------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| **`pheno_table_<species>.txt`**     | **Predicted phenotypes for the species chosen** (for example `pheno_table_enterococcus_faecium.txt`). **Main result** |
| `pheno_table.txt`                   | Predicted phenotypes for **all** antimicrobials in the database (interpret with caution)                              |
| `ResFinder_results_tab.txt`         | Acquired resistance genes found, as a tab-separated table                                                             |
| `ResFinder_results_table.txt`       | Acquired genes grouped by antibiotic class                                                                            |
| `ResFinder_results.txt`             | Acquired genes grouped by class, with the alignments to the reference genes                                           |
| `ResFinder_Hit_in_genome_seq.fsa`   | FASTA sequences of the hits in your genome                                                                            |
| `ResFinder_Resistance_gene_seq.fsa` | FASTA sequences of the reference genes in the database                                                                |
| **`PointFinder_results.txt`**       | **Point mutations found** and the resistance they cause                                                               |
| `PointFinder_table.txt`             | Genes scanned for point mutations, with the mutations found                                                           |
| `PointFinder_prediction.txt`        | Prediction per antibiotic class (1 = resistance predicted, 0 = none detected)                                         |
| `<input_filename>.json`             | All results in a standard JSON file                                                                                   |

### Key tables and their columns

**`ResFinder_results_tab.txt`** (one row per gene found):

| Column                         | Meaning                                                               |
| ------------------------------ | --------------------------------------------------------------------- |
| `Resistance gene`              | Name of the gene (and allele) found                                   |
| `Identity`                     | Percentage identity to the reference gene                             |
| `Alignment Length/Gene Length` | Aligned length over the length of the reference gene                  |
| `Coverage`                     | Percentage of the reference gene covered                              |
| `Position in reference`        | Aligned positions in the reference gene                               |
| `Contig`                       | **Molecule** (contig) where the gene was found: chromosome or plasmid |
| `Position in contig`           | Coordinates in the contig                                             |
| `Phenotype`                    | Antimicrobial(s) to which the gene is linked                          |
| `Accession no.`                | Accession number of the reference gene                                |

**`pheno_table_<species>.txt`** (one row per antimicrobial in the species panel):

| Column                    | Meaning                                                                |
| ------------------------- | ---------------------------------------------------------------------- |
| `Antimicrobial`           | Antimicrobial compound                                                 |
| `Class`                   | Antimicrobial class                                                    |
| `WGS-predicted phenotype` | Prediction (resistant, or no resistance detected)                      |
| `Match`                   | Comparison with a measured phenotype; not informative in this exercise |
| `Genetic background`      | Genes and/or mutations that support the prediction                     |

**`PointFinder_results.txt`** (one row per mutation found):

| Column              | Meaning                                                  |
| ------------------- | -------------------------------------------------------- |
| `Mutation`          | Gene and mutation (for example `gene`, position, change) |
| `Nucleotide change` | Change at DNA level                                      |
| `Amino acid change` | Change at protein level                                  |
| `Resistance`        | Antimicrobial(s) affected                                |
| `PMID`              | Publication supporting the association                   |

### View the tables in a readable format

```bash
cd results/resfinder_$BASE

# Predicted phenotypes for the species (full table)
column -t -s$'\t' pheno_table_enterococcus_faecium.txt | less -S

# Acquired genes: selected columns, chosen by name
awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}
            {print $h["Resistance gene"],$h["Identity"],$h["Coverage"],$h["Contig"],$h["Phenotype"]}' \
    ResFinder_results_tab.txt | column -t

# Number of genes per contig (chromosome versus plasmids)
awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}
            {n[$h["Contig"]]++} END{for(c in n) print c, n[c]}' \
    ResFinder_results_tab.txt

# Point mutations found
column -t -s$'\t' PointFinder_results.txt
```

### How to interpret the results

- **Start with `pheno_table_<species>.txt`:** it is the result designed for the species chosen. The file `pheno_table.txt` includes all antimicrobials and should be used with caution.
- **Look at `Genetic background`:** it shows which gene or mutation supports each predicted phenotype.
- **Check `Identity` and `Coverage`:** hits close to 100% on both are reliable; values near the thresholds (80% identity, 60% coverage by default) need careful review, as they may be related genes or partial genes.
- **Check `Contig`:** in a closed genome, this shows whether a resistance gene is on the chromosome or a plasmid. This is important because plasmid genes can spread.
- **Point mutations:** they appear only with `--point` and a supported species. Look at `PointFinder_results.txt`.
- **Genotype is different from phenotype:** the predictions are rules based on known genes and mutations. Mechanisms missing from the database, or low-accuracy predictions for some antimicrobials, can lead to wrong results.
- **No hits does not mean susceptible:** it means that no known determinant was found.

---

## 6. Common problems

| Problem                                             | Cause and solution                                                                                                                         |
| --------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| `Could not locate ResFinder database path`          | The environment variables are not set in this terminal. Set them (section 2.4) or use `-db_res` and `-db_point`                            |
| `blastn` or `kma` not found                         | The environment is not active, or the programs are not installed. Run `conda activate resfinder`, or use `-b` and `-k`                     |
| Error about the species or no point mutations       | Use the full scientific name between quotation marks. With `--ignore_missing_species` the error is ignored but point mutations are skipped |
| There is no `pheno_table_<species>.txt` file        | `-s` was not given, or the species has no panel. Only `pheno_table.txt` is produced                                                        |
| No point mutations are reported                     | `--point` or `-s` is missing, or the species has no PointFinder database                                                                   |
| Errors when analysing reads                         | The databases are not indexed with KMA. Run `python3 INSTALL.py kma_index` in each database folder                                         |
| `git clone` of the databases fails                  | No access to Bitbucket from your network. Check the connection and proxy settings                                                          |
| `pip install resfinder` fails or the program breaks | Python is older than 3.10, or another installation conflicts. Use a clean conda environment                                                |

---

## 7. Citation

When using ResFinder, cite:

> Bortolaia V, Kaas RS, Ruppe E, et al. *ResFinder 4.0 for predictions of phenotypes from genotypes.* J Antimicrob Chemother. 2020;75(12):3491-3500. doi:10.1093/jac/dkaa345

If you use point mutations (PointFinder), also cite:

> Zankari E, Allesøe R, Joensen KG, Cavaco LM, Lund O, Aarestrup FM. *PointFinder: a novel web tool for WGS-based detection of antimicrobial resistance associated with chromosomal point mutations in bacterial pathogens.* J Antimicrob Chemother. 2017;72(10):2764-2768. doi:10.1093/jac/dkx217

The alignment programs used by ResFinder:

> Camacho C, Coulouris G, Avagyan V, et al. *BLAST+: architecture and applications.* BMC Bioinformatics. 2009;10:421.

> Clausen PTLC, Aarestrup FM, Lund O. *Rapid and precise alignment of raw reads against redundant databases with KMA.* BMC Bioinformatics. 2018;19:307.

Also report the **software version** (`python -m resfinder -v`) and the **database versions** (commit or date of each repository).

Repository: <https://github.com/genomicepidemiology/resfinder> · Web server: <https://cge.food.dtu.dk/services/ResFinder/>

---

## Verify before the class

**Run the complete workflow once:**

- [ ] That `pip install resfinder` works with the Python version in the environment, and the version installed (`python -m resfinder -v`).
- [ ] That `-s "Enterococcus faecium"` is accepted and that the output file is named `pheno_table_enterococcus_faecium.txt`.
- [ ] The actual file names and column headers in the installed version; the tables in section 5 and the `awk` commands depend on them (especially `Contig`, `Resistance gene`, and `Phenotype`).
- [ ] The default values of `-l` and `-t` (0.60 and 0.80) with `python -m resfinder -h`.
- [ ] Which genes, mutations, and predicted phenotypes appear in this strain, and on which contigs (chromosome or plasmids).
