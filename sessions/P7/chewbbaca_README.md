# chewBBACA: cgMLST allele calling of a closed *Enterococcus faecium* genome

Practical guide for the bioinformatics course. Goal: install chewBBACA, prepare an *Enterococcus faecium* cgMLST schema, run the allele calling on **one genome** annotated with Bakta, and interpret the results.

---

## Contents

- [chewBBACA: cgMLST allele calling of a closed *Enterococcus faecium* genome](#chewbbaca-cgmlst-allele-calling-of-a-closed-enterococcus-faecium-genome)
  - [Contents](#contents)
  - [1. What does chewBBACA do?](#1-what-does-chewbbaca-do)
  - [2. Recommended installation (without Docker)](#2-recommended-installation-without-docker)
    - [2.1 Create the environment](#21-create-the-environment)
    - [2.2 Get a schema](#22-get-a-schema)
    - [2.3 Verify the installation](#23-verify-the-installation)
  - [3. Input](#3-input)
  - [4. Basic usage](#4-basic-usage)
    - [4.0 Preparation](#40-preparation)
    - [4.1 Allele calling](#41-allele-calling)
    - [4.2 Run with extra output files](#42-run-with-extra-output-files)
    - [4.3 Evaluate the result (optional)](#43-evaluate-the-result-optional)
    - [4.4 Several genomes: extract the cgMLST (optional)](#44-several-genomes-extract-the-cgmlst-optional)
    - [4.5 Example with sequencing data (optional)](#45-example-with-sequencing-data-optional)
    - [4.6 Useful options](#46-useful-options)
  - [5. Expected output](#5-expected-output)
    - [`results_alleles.tsv`](#results_allelestsv)
    - [Classifications](#classifications)
    - [`results_contigsInfo.tsv`](#results_contigsinfotsv)
    - [View the results in a readable format](#view-the-results-in-a-readable-format)
    - [How to interpret the results](#how-to-interpret-the-results)
  - [6. Common problems](#6-common-problems)
  - [7. Citation](#7-citation)

---

## 1. What does chewBBACA do?

chewBBACA ("BSR-Based Allele Calling Algorithm") is a software suite for creating, running, and evaluating **gene-by-gene typing schemas**: core genome MLST (**cgMLST**) and whole genome MLST (**wgMLST**). It compares the genes of a genome with a **schema** (a collection of loci, each with its known alleles) and assigns an allele number to every locus. The result is an **allelic profile**: one number per locus (more than 1,000 loci in a typical cgMLST schema, compared with 7 in classical MLST).

In this practical we use the **allele calling** step (`AlleleCall`), which is the core of the tool:

1. Genes are predicted in the genome (Pyrodigal).
2. Each gene is compared with the schema alleles (exact matches first, then BLAST Score Ratio, BSR).
3. Each locus gets an allele number, a newly inferred allele, or a classification explaining why it could not be called.

Allelic profiles from several genomes can be compared to estimate how closely related the isolates are (outbreak investigation, population studies).

**What it does not do:**

- **It does not detect plasmids or resistance genes.** It types the isolate through its core genes. However, in a closed genome, the `results_contigsInfo.tsv` file indicates **which molecule** (chromosome or plasmid) each locus is on.
- **It does not include a schema.** You must provide one (downloaded or adapted from an external source). **chewBBACA does not choose or check the species**.
- **A single genome gives a profile, not a relationship.** To say whether isolates are related you need at least two genomes and a distance threshold appropriate for the species and the schema.

---

## 2. Recommended installation (without Docker)

chewBBACA is installed through **conda/Bioconda**, which also installs its dependencies (BLAST, MAFFT, FastTree, Pyrodigal). Docker is **not needed** for this exercise.

> **Operating system:** Linux or macOS. On Windows, use WSL2 (Ubuntu).

If you do not have conda, install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Miniforge](https://github.com/conda-forge/miniforge) and restart the terminal.

### 2.1 Create the environment

```bash
conda create -y -c conda-forge -c bioconda -n chewbbaca chewbbaca
conda activate chewbbaca
```

- `-n chewbbaca`: name of the isolated environment.
- `-c conda-forge -c bioconda`: download channels.
- `conda activate chewbbaca`: enters the environment. Repeat it in every new terminal.

### 2.2 Get a schema

chewBBACA needs a schema before running. For *E. faecium*, the public cgMLST scheme from de Been et al. (2015) has **1,423 loci** and is available at Ridom's cgMLST.org. A schema from Ridom must be **adapted** (`PrepExternalSchema`) before use.

```bash
# Download the alleles of the scheme from cgMLST.org (internet access required).
# NOTE: the scheme name follows the pattern <Species><number of loci>; https://www.cgmlst.org/ncs
# We use -L to follow redirects, and -A to set a user agent (otherwise the server may reject the request).
# We use -o to specify the output file name (ZIP file with all loci in FASTA format).
curl -L -A "Mozilla/5.0" -o efaecium_cgMLST_alleles.zip "https://www.cgmlst.org/ncs/schema/991893/alleles/"
# We use -q for quiet unzip, which does not print the list of files extracted.
# We use -d to specify the output folder for the extracted FASTA files (one per locus).
unzip -q efaecium_cgMLST_alleles.zip -d efaecium_cgMLST

# Adapt the schema for chewBBACA.
chewBBACA.py PrepExternalSchema -g efaecium_cgMLST -o efaecium_schema --cpu 4
```

- `PrepExternalSchema`: validates the alleles (complete coding sequences, no ambiguous bases), chooses **representative alleles** for each locus, and writes a schema in the format chewBBACA needs. Use `-g` for the folder of external alleles and `-o` for the new schema.

> **Alternative: Chewie-NS.** If the species is available in the [Chewie-NS](https://chewbbaca.online/) server, the schema can be downloaded **ready to use** (with its Prodigal training file included):
>
> ```bash
> chewBBACA.py NSStats -m species # list species and their IDs
> chewBBACA.py NSStats -m schemas --sp <SPECIES_ID> # list the schemas of a species
> chewBBACA.py DownloadSchema -sp <SPECIES_ID> -sc <SCHEMA_ID> -o efaecium_schema
> ```
>
> The output folder must be empty or not exist yet. If not, delete it or change its name.

### 2.3 Verify the installation

```bash
chewBBACA.py -h # list of modules
chewBBACA.py AlleleCall -h # options of the allele calling
conda list chewbbaca # installed version
ls efaecium_schema | head # locus files (.fasta) and the "short" folder
```

> **Reproducibility:** when publishing results, report the chewBBACA **version** and the **schema** used (source, name, and download date).

---

## 3. Input

chewBBACA accepts **assembled genomes** in FASTA format (extensions such as `.fasta` or `.fna`). Each file is one genome. The input option `-i` must be a **folder** with the FASTA files, or a **text file** with one path per line.

| Bakta file | Contents                       | Used?                 |
| ---------- | ------------------------------ | --------------------- |
| **`.fna`** | Assembled genome (nucleotides) | **Yes (recommended)** |
| `.faa`     | Annotated proteins             | No                    |
| `.gff3`    | Protein coordinates            | No                    |
| `.gbff`    | GenBank annotated genome       | No                    |

chewBBACA predicts the genes itself, so the Bakta annotation is not used. The genome contains the chromosome and the plasmids; all contigs are analysed together.

**Genome path for this exercise**:

```
path/to/GCF_000250945.2_ASM25094v2.fna
```

> **Sequencing data (reads):** chewBBACA **does not accept reads** (FASTQ), only assemblies. Assemble the reads first (see section 4.5).

---

## 4. Basic usage

### 4.0 Preparation

```bash
# Set the working directory and create the results folder.
WORK_DIR=~/course/users/your-folder/work
mkdir -p "$WORK_DIR/results"
cd $WORK_DIR

# Define the paths to the genome and to the adapted schema.
# Inside the genome folder, you can have several genomes (one FASTA file per genome).
genomes=/path/to/folder/with/genomes
SCHEMA=$WORK_DIR/efaecium_schema
```

### 4.1 Allele calling

```bash
chewBBACA.py AlleleCall \
    -i $genomes \
    -g $SCHEMA \
    -o results/allele_calls \
    --cpu 4
```

- `-i genomes`: folder with the genome(s) to analyse.
- `-g $SCHEMA`: schema folder.
- `-o results/allele_calls`: output folder. If it already exists, a subfolder `results_<TIMESTAMP>` is created inside it.
- `--cpu 4`: number of CPU cores.

By default the process uses the **Prodigal training file stored in the schema folder** (if the schema has one), so `--ptf` is not needed.

> **The schema changes during the run.** When new alleles are found, chewBBACA **adds them to the schema**. If several people or processes use the same schema folder at the same time, add `--no-inferred` (new alleles are reported but not added), or give each one a copy of the schema. Before sharing a schema, run it once on a single genome.

### 4.2 Run with extra output files

```bash
chewBBACA.py AlleleCall \
    -i $genomes \
    -g $SCHEMA \
    -o results/allele_calls_extra \
    --output-novel \
    --output-missing \
    --output-masked \
    --cpu 4
```

- `--output-novel`: FASTA file with the new alleles inferred in this run (`novel_alleles.fasta`).
- `--output-missing`: FASTA and TSV files with the sequences that caused loci to be classified as `ASM`, `ALM`, `PLOT3`, `PLOT5`, `LOTSC`, `NIPH`, `NIPHEM`, or `PAMA` (see section 5).
- `--output-masked`: TSV file with *masked* profiles, where special classes are replaced by `0` and the `INF-` prefix is removed (`results_alleles_masked.tsv`).

### 4.3 Evaluate the result (optional)

```bash
chewBBACA.py AlleleCallEvaluator \
    -i results/allele_calls \
    -g $SCHEMA \
    -o results/allele_call_evaluator \
    --light \
    --cpu 4
```

`AlleleCallEvaluator` builds an **interactive HTML report** (`allelecall_report.html`) with classification counts per genome and per locus. Open it in a web browser. With **one genome** use `--light`, which skips the presence-absence matrix, the distance matrix, and the tree (they need several genomes).

The schema itself can also be evaluated (loci size, diversity, alignments):

```bash
chewBBACA.py SchemaEvaluator -g $SCHEMA -o results/schema_evaluator --cpu 4
```

### 4.4 Several genomes: extract the cgMLST (optional)

With **several** genomes in `genomes/`, `AlleleCall` runs in the same way. Then, `ExtractCgMLST` determines which loci form the **core genome** in that dataset:

```bash
chewBBACA.py ExtractCgMLST \
    -i results/allele_calls/results_alleles.tsv \
    -o results/cgmlst_matrix
```

- `--t`: minimum proportion of genomes that must contain a locus for it to be core (default: 0.95, 0.99, and 1). For example, `--t 0.95`.

The matrix `cgMLST95.tsv` can then be opened in [GrapeTree](https://github.com/achtman-lab/GrapeTree) (not part of chewBBACA) to draw a minimum spanning tree:

```bash
conda install -n chewbbaca -c bioconda grapetree
grapetree # "Load Data" > select cgMLST95.tsv > method MSTreeV2
```

> With a single genome, `ExtractCgMLST` is not informative: the "core genome" is just the loci found in that genome.

### 4.5 Example with sequencing data (optional)

chewBBACA requires an assembly. With Illumina *paired-end* reads, assemble them first, for example with SPAdes (available through conda; **not part of chewBBACA**):

```bash
# Install SPAdes (if not already installed).
conda install -n chewbbaca -c conda-forge -c bioconda spades
spades.py --isolate -1 reads_R1.fastq.gz -2 reads_R2.fastq.gz -o spades_out

# Put the assembly in its own folder and run the allele calling.
mkdir -p genomes_reads
cp spades_out/contigs.fasta genomes_reads/sample.fasta
chewBBACA.py AlleleCall -i genomes_reads -g $SCHEMA -o results/allele_calls_reads --cpu 4
```

> With fragmented assemblies, `PLOT3`/`PLOT5` classifications (genes cut at the edge of a contig) and `LNF` (locus not found) are more common.

### 4.6 Useful options

| Option                                                                           | Function                                                                                                                 |
| -------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `-i`                                                                             | Folder with FASTA files, or text file with one path per line                                                             |
| `-g`                                                                             | Schema folder                                                                                                            |
| `-o`                                                                             | Output folder                                                                                                            |
| `--cpu`                                                                          | Number of CPU cores                                                                                                      |
| `--ptf`                                                                          | Prodigal training file. Default: the one stored in the schema. Recommended for consistent results if the schema has none |
| `--no-inferred`                                                                  | Reports new alleles without adding them to the schema (needed when several processes share a schema)                     |
| `--gl`                                                                           | File with a list of loci: allele calling only for those loci (for example, `cgMLSTschema95.txt` from `ExtractCgMLST`)    |
| `--bsr`                                                                          | BLAST Score Ratio threshold. Default: the value stored in the schema                                                     |
| `--mode`                                                                         | 1 to 4. Mode 4 (default) is the complete analysis; modes 1-3 are faster but do less (exact matches or partial analysis)  |
| `--cds-input`                                                                    | Input FASTA files already contain coding sequences: skips gene prediction                                                |
| `--output-novel`, `--output-missing`, `--output-unclassified`, `--output-masked` | Extra output files                                                                                                       |
| `--hash-profiles`                                                                | Profiles with hashed alleles (for example, `crc32`)                                                                      |

Get the full list with `chewBBACA.py AlleleCall -h`.

---

## 5. Expected output

The output folder contains:

| File                                           | Contents                                                                       |
| ---------------------------------------------- | ------------------------------------------------------------------------------ |
| **`results_alleles.tsv`**                      | **Allelic profile**: one row per genome, one column per locus. **Main result** |
| `results_statistics.tsv`                       | Number of loci per classification (EXC, INF, LNF...) for each genome           |
| `results_contigsInfo.tsv`                      | Coordinates of each locus in the genome (contig, start, stop, strand)          |
| `cds_coordinates.tsv`                          | Coordinates of all CDSs predicted in each genome                               |
| `loci_summary_stats.tsv`                       | Classification counts per locus                                                |
| `invalid_cds.txt`                              | CDSs discarded (too short or with ambiguous bases)                             |
| `paralogous_counts.tsv`, `paralogous_loci.tsv` | Loci that matched CDSs similar to other loci (paralogs)                        |
| `logging_info.txt`                             | Summary of the run                                                             |

### `results_alleles.tsv`

First column: genome identifier. Remaining columns: **one per locus**. The value is an allele number or a classification:

| FILE            | locus1 | locus2 | locus3 | locus4 | locus5 | …   | locus1423 |
| --------------- | ------ | ------ | ------ | ------ | ------ | --- | --------- |
| *(genome name)* | 12     | INF-3  | 1      | LNF    | PLOT3  | …   | NIPH      |

*(Schematic example. Values depend on the genome and the schema.)*

### Classifications

| Value           | Meaning                                                                                                             |
| --------------- | ------------------------------------------------------------------------------------------------------------------- |
| *number*        | **EXC**: exact match (100% DNA identity) with a known allele                                                        |
| `INF-n`         | **INF**: new allele **inferred** (similar to the locus, but not identical to any known allele). Added to the schema |
| `LNF`           | **Locus Not Found**: no similar sequence found                                                                      |
| `PLOT3`/`PLOT5` | Possible Locus On the Tip of a contig: the gene may be cut at a contig edge                                         |
| `LOTSC`         | Locus Bigger Than Sequence Contig: the matched allele is larger than the contig                                     |
| `NIPH`/`NIPHEM` | Non-Informative Paralogous Hit: several CDSs of the genome match the same locus (`EM` = exact matches)              |
| `ASM`/`ALM`     | Allele Smaller/Larger than Mode: size deviates more than 20% from the typical size of the locus                     |
| `PAMA`          | Paralogous Match: the CDS is similar to more than one locus                                                         |

Only `EXC` and `INF` are valid allele calls. The other classes mark loci that cannot be used reliably.

### `results_contigsInfo.tsv`

For each locus found, a value with the format `contig&start-stop&strand` (for example, `contig2&162560-161414&-1`). Strand `1` is forward and `-1` is reverse. For loci not found or with special classes, the classification is shown instead. In a closed genome, the contig tells you whether the locus is in the **chromosome or in a plasmid**.

### View the results in a readable format

```bash
# Classification counts for the genome
column -t -s$'\t' results/allele_calls/results_statistics.tsv | less -S

# Count of loci by class in results_alleles.tsv (numbers = EXC, INF- = INF)
tail -n +2 results/allele_calls/results_alleles.tsv | cut -f2- | tr '\t' '\n' \
    | sed -E 's/^INF-.*/INF/; s/^[0-9]+$/EXC/' | sort | uniq -c

# Number of loci per contig (chromosome versus plasmids)
tail -n +2 results/allele_calls/results_contigsInfo.tsv | cut -f2- | tr '\t' '\n' \
    | grep '&' | cut -d'&' -f1 | sort | uniq -c
```

### How to interpret the results

- **Check `results_statistics.tsv` first:** a good, closed genome should have most loci as `EXC` or `INF` and few or absent `LNF`.
- **Many special classes** (`PLOT`, `LOTSC`, `NIPH`, `ASM`, `ALM`, `PAMA`) usually mean a low-quality genome (fragmented or contaminated).
- **Many `LNF`** may mean that the schema does not fit the species, that the genome is incomplete, or that the training file is not suitable.
- **`INF-n` alleles** are new for this schema; they are valid and are added to the schema (unless `--no-inferred` is used).
- **A profile alone does not show relatedness:** compare profiles from several genomes (allelic distances) and use thresholds proposed for the species and schema.
- **Missing loci** (`LNF` and the special classes) are not counted as differences when computing distances in `ExtractCgMLST` (they are masked as `0`).

---

## 6. Common problems

| Problem                                           | Cause and solution                                                                                                 |
| ------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| `chewBBACA.py: command not found`                 | The environment is not active. Run `conda activate chewbbaca`                                                      |
| Error when passing a single `.fna` file to `-i`   | `-i` expects a **folder** (or a text file with paths). Copy the genome to a folder                                 |
| `DownloadSchema` does not download anything       | The output folder is not empty. Use an empty or non-existent folder                                                |
| Results appear in a `results_<TIMESTAMP>` folder  | The `-o` folder already existed. Use a new name or look inside the subfolder                                       |
| Many `LNF` loci                                   | Wrong schema or species, low-quality genome, or no training file. Check the assembly and the schema                |
| Many `PLOT`, `NIPH`, `ASM`, or `ALM` classes      | Fragmented or contaminated genome. Check the assembly quality                                                      |
| The schema is corrupted after running in parallel | Several processes updated the same schema. Use `--no-inferred` or a separate copy of the schema for each user      |
| The adapted schema has no training file           | Ridom schemas do not include one. Provide `--ptf` (in `PrepExternalSchema` or `AlleleCall`) for consistent results |
| Installation fails on Mac ARM or Windows          | Use WSL2 (Windows) or check the Bioconda requirements for your platform                                            |

---

## 7. Citation

When using chewBBACA, cite:

> Mamede R, Vila-Cerqueira P, Carriço JA, Ramirez M. *chewBBACA 3: lowering the barrier for scalable and detailed whole- and core-genome multilocus sequence typing.* Genome Med. 2026;18:51. doi:10.1186/s13073-026-01625-x

If you use a schema downloaded from Chewie-NS, also cite:

> Mamede R, Vila-Cerqueira P, Silva M, Carriço JA, Ramirez M. *Chewie Nomenclature Server (chewie-NS): a deployable nomenclature server for easy sharing of core and whole genome MLST schemas.* Nucleic Acids Res. 2021;49:D660–D666. doi:10.1093/nar/gkaa889

For the *E. faecium* cgMLST scheme:

> de Been M, Pinholt M, Top J, et al. *Core genome multilocus sequence typing scheme for high-resolution typing of Enterococcus faecium.* J Clin Microbiol. 2015;53(12):3788-3797. doi:10.1128/JCM.01946-15

Also report the **software version** (`conda list chewbbaca`) and the **schema** used.

Repository: <https://github.com/B-UMMI/chewBBACA> · Documentation: <https://chewbbaca.readthedocs.io>

---

**Verify before the class (run the complete workflow once):**

- [ ] That the scheme name `Efaecium1423` and the download URL on cgMLST.org are correct, and that the download works from the classroom network.
- [ ] Whether an *E. faecium* schema exists in Chewie-NS (`NSStats`) and its species and schema IDs. If so, decide which option to use in section 2.2.
- [ ] Whether to provide a Prodigal training file (`--ptf`) for the Ridom schema, and where to get it.
- [ ] How long `PrepExternalSchema` and `AlleleCall` take with 4 cores, and the disk space the schema uses. Prepare the schema **before** the class.
- [ ] That the schema is restored (or copied) between runs, since `AlleleCall` adds new alleles to it.
- [ ] That the `.fna` file of this genome is accepted and what the genome identifier in `results_alleles.tsv` looks like.
- [ ] The actual counts for this strain (`EXC`, `INF`, `LNF`, special classes) and the contigs (chromosome or plasmids) in `results_contigsInfo.tsv`. Replace the schematic tables in section 5 if desired.
- [ ] That `AlleleCallEvaluator --light` works with a single genome, and how long `SchemaEvaluator` takes.
- [ ] Which additional *E. faecium* genomes will be used for the `ExtractCgMLST` and GrapeTree part (section 4.4), and the file names (`cgMLST95.tsv`).
- [ ] The software version used (`conda list chewbbaca`).
- [ ] The installation on the students' machines (especially Mac ARM and Windows/WSL2).
- [ ] The SPAdes example in section 4.5 (it is not part of chewBBACA; adjust if using a different assembler).