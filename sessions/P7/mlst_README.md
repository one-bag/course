# mlst: sequence typing (MLST) of a closed *Enterococcus faecium* genome

Practical guide for the bioinformatics course. Goal: install `mlst`, run it on **one genome** annotated with Bakta, and interpret the results.

---

## Contents

- [mlst: sequence typing (MLST) of a closed *Enterococcus faecium* genome](#mlst-sequence-typing-mlst-of-a-closed-enterococcus-faecium-genome)
  - [Contents](#contents)
  - [1. What does mlst do?](#1-what-does-mlst-do)
  - [2. Installation](#2-installation)
  - [3. Input](#3-input)
  - [4. Basic usage](#4-basic-usage)
    - [4.1 Preparation](#41-preparation)
    - [4.2 Recommended run: fixed scheme and full output](#42-recommended-run-fixed-scheme-and-full-output)
    - [4.3 Other output formats and batch processing](#43-other-output-formats-and-batch-processing)
    - [4.4 Example with sequencing data (optional)](#44-example-with-sequencing-data-optional)
    - [4.5 Useful options](#45-useful-options)
  - [5. Output and interpretation](#5-output-and-interpretation)
    - [5.1 Output formats](#51-output-formats)
    - [5.2 STATUS interpretation](#52-status-interpretation)
    - [5.3 Allele symbols and thresholds](#53-allele-symbols-and-thresholds)
    - [5.4 Interpreting an MLST profile](#54-interpreting-an-mlst-profile)
    - [5.5 Inspecting the results](#55-inspecting-the-results)
  - [6. Common problems](#6-common-problems)
  - [7. Citation](#7-citation)

---

## 1. What does mlst do?

`mlst` (Torsten Seemann) scans assembled genomes against **PubMLST** typing schemes to assign a **Sequence Type (ST)** using Multilocus Sequence Typing (MLST). Each scheme uses a set of housekeeping genes (*loci*); each distinct sequence is assigned an allele number, and the combination of alleles defines the ST.

For *E. faecium*, the scheme is `efaecium`, which uses seven loci: `adk`, `atpA`, `ddl`, `gdh`, `gyd`, `purK`, and `pstS`.

**Applications and limitations:**
- Provides standardised lineage/clone nomenclature and allows comparisons between isolates and studies.
- Can support preliminary outbreak investigations, but an ST is not a phylogeny. Different strains may share an ST despite substantial genomic differences. For higher-resolution comparisons, use cgMLST (e.g. chewBBACA).
- Does not detect antimicrobial resistance genes or plasmid types; use tools such as AMRFinderPlus, ResFinder, PlasmidFinder or MOB-suite for those analyses.
- The scheme loci are chromosomal. However, `mlst` searches all sequences supplied in the input assembly and does not automatically exclude plasmids.

---

## 2. Installation

`mlst` is available through **Bioconda**, which installs the tool and its dependencies, including BLAST and Perl modules. Docker is not required.

**Requirements:** Linux or macOS; on Windows, use WSL2 (Ubuntu).

If necessary, install [Miniconda](https://docs.conda.io/en/latest/miniconda.html) or [Miniforge](https://github.com/conda-forge/miniforge) first.

```bash
# Create and activate the environment.
conda create -y -c conda-forge -c bioconda -n mlst mlst
conda activate mlst
```

The environment isolates the tool and its dependencies. Activate it again whenever opening a new terminal.

**Database:** PubMLST schemes are bundled with the Conda package; no separate download is required. The database snapshot therefore depends on the installed package version.

Verify the installation:

```bash
mlst --help
mlst --version
mlst --info
mlst --list | tr ' ' '\n' | grep -i efaecium
```

`--info` reports scheme information, including loci, allele and ST counts, and database dates. Confirm that `efaecium` is available.

> **Reproducibility:** record the software version and bundled PubMLST database snapshot/date when reporting results.

---

## 3. Input

`mlst` accepts assembled nucleotide sequences in FASTA, GenBank or EMBL format, including gzip-, bzip2- or zip-compressed files. It does not accept FASTQ reads, protein sequences or standalone annotation files.

| Bakta file | Contents                                  | Used?                 |
| ---------- | ----------------------------------------- | --------------------- |
| **`.fna`** | Assembled genome (nucleotide sequences)   | **Yes (recommended)** |
| `.gbff`    | GenBank annotated genome                  | Yes                   |
| `.faa`     | Annotated proteins                        | No                    |
| `.gff3`    | Genome annotation and feature coordinates | No                    |

The input is supplied as a **positional argument**, without an input option such as `-n`. GenBank and EMBL files are converted internally to FASTA using `any2fasta`; their annotations are not used to determine alleles.

**Genome path for this exercise:**

```text
path/to/GCF_000250945.2_ASM25094v2.fna
```

> **Sequencing reads:** assemble FASTQ data before running `mlst` (section 4.4).  
> **Chromosomes and plasmids:** all sequences in the input are searched. Use a chromosome-only FASTA when chromosome-only analysis is required.

---

## 4. Basic usage

### 4.1 Preparation

```bash
WORK_DIR=~/course/users/your-folder/work
mkdir -p "$WORK_DIR/results"
cd "$WORK_DIR"

# Input genome and sample identifier.
FNA="/path/to/GCF_000250945.2_ASM25094v2.fna"
BASE=$(basename "$FNA" .fna)
```

### 4.2 Recommended run: fixed scheme and full output

```bash
mlst \
    --full \
    --scheme efaecium \
    --label "$BASE" \
    --threads 4 \
    --outfile results/mlst.tsv \
    "$FNA"
```

`--full` produces the detailed tabular output; `--scheme` forces the known *E. faecium* scheme; `--label` replaces the input path with the sample identifier; `--threads` sets the number of BLAST threads (default: 1); and `--outfile` saves the results.

`--scheme` is not generally required for `--full`, but is useful when the organism is known and consistent scheme selection is desired. It is required for `--legacy`.

Alternatively, save standard output using shell redirection:

```bash
mlst --full --scheme efaecium --label "$BASE" "$FNA" > results/mlst.tsv
```

Use `--quiet` to suppress messages written to stderr.

Use `--csv` or `--json` to produce other output formats.

### 4.3 Other output formats and batch processing

**Automatic scheme detection**

```bash
mlst --full --label "$BASE" "$FNA" --outfile results/mlst_auto.tsv
```

`mlst` searches the available schemes and selects the best match according to the allelic matching score. The default minimum score for accepting an automatically selected scheme is 50. This is useful when the species or scheme is unknown; otherwise, specify `--scheme`.

**Legacy table**

```bash
mlst --legacy --scheme efaecium --label "$BASE" "$FNA" --outfile results/mlst_legacy.tsv 
```

Produces a header and one separate column per locus instead of combining locus and allele as `gene(allele)`. Requires `--scheme`.

**Same genome in GenBank format**

```bash
GBFF="${FNA%.fna}.gbff"

mlst --full --scheme efaecium --label "$BASE" "$GBFF" --outfile results/mlst_genbank.tsv 
```

The FASTA and GenBank files should produce the same MLST profile if they contain exactly the same nucleotide sequences. GenBank annotations are not used.

**Multiple genomes (batch processing)**

```bash
mlst --full --scheme efaecium --nopath /path/to/genomes/*.fna --outfile results/mlst_all.tsv
```

Each genome produces one row. Omit `--label`, which is only valid for a single input file. `--nopath` retains filenames without directory paths.

### 4.4 Example with sequencing data (optional)

`mlst` requires an assembly. With Illumina *paired-end* reads, assemble them first using a separate assembler such as SPAdes (available through Bioconda; **not part of mlst**).

```bash
# Install SPAdes separately if necessary.
conda install -n mlst -c conda-forge -c bioconda spades

# Assemble paired-end reads.
spades.py --isolate \
    -1 reads_R1.fastq.gz \
    -2 reads_R2.fastq.gz \
    -o spades_out

# Run MLST on the assembled contigs.
mlst --full --scheme efaecium --label sample \
    --outfile results/mlst_reads.tsv \
    spades_out/contigs.fasta
```

SPAdes recommends `--isolate` for high-coverage bacterial isolate Illumina data and read trimming before assembly.

> Fragmented assemblies may split a locus between contigs, resulting in a partial match (`n?`) or a missing allele (`-`).

### 4.5 Useful options

| Option                 | Function                                                                                                                                     |
| ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------- |
| `--scheme`             | Forces a specific PubMLST scheme.                                                                                                            |
| `--info`               | Reports available schemes, loci, allele and ST counts, and database dates.                                                                   |
| `--list`, `--longlist` | Lists available schemes and, with `--longlist`, their loci.                                                                                  |
| `--full`               | Detailed output with `FILE`, `SCHEME`, `ST`, `STATUS`, `SCORE` and `ALLELES`. Recommended.                                                   |
| `--legacy`             | Older table with a header and one column per locus; requires `--scheme`.                                                                     |
| `--label`              | Custom sample identifier instead of the input path; single input only.                                                                       |
| `--nopath`             | Removes directory paths from filenames in the output.                                                                                        |
| `--outfile`            | Writes tabular output to a specified file instead of stdout.                                                                                 |
| `--csv`                | Produces comma-separated output; compatible with `--full` and `--legacy`.                                                                    |
| `--json`               | Additionally writes results to a JSON file.                                                                                                  |
| `--novel`              | Saves identified novel full-length allele sequences to FASTA for submission to PubMLST.                                                      |
| `--threads`            | Number of BLAST threads (default: 1).                                                                                                        |
| `--quiet`              | Suppresses messages written to stderr.                                                                                                       |
| `--fofn`               | Reads input genome paths from a file, one per line.                                                                                          |
| `--minid`              | Minimum nucleotide identity for reporting similar novel or partial alleles (default: 95-->95%).                                              |
| `--mincov`             | Minimum percentage of the reference allele covered to report a partial allele (default: 50-->50%).                                           |
| `--minscore`           | Minimum score (0–100) for automatic scheme selection (default: 50). Does not filter scheme selection when `--scheme` is explicitly supplied. |

Keep `--minid`, `--mincov` and `--minscore` at their defaults unless there is a specific justification for changing them. Check the installed version's complete options with `mlst --help`.

---

## 5. Output and interpretation

### 5.1 Output formats

The default output is a headerless TSV table with one row per genome:

```text
FILE    SCHEME    ST    locus1(allele)    locus2(allele)    ...    locus7(allele)
```

For `efaecium`, the seven loci are `adk`, `atpA`, `ddl`, `gdh`, `gyd`, `purK` and `pstS`.

The recommended `--full` output adds a header and reports six columns:

```text
FILE    SCHEME    ST    STATUS    SCORE    ALLELES
```

| Column    | Meaning                                                                            |
| --------- | ---------------------------------------------------------------------------------- |
| `FILE`    | Input filename or identifier supplied with `--label`.                              |
| `SCHEME`  | Assigned or explicitly selected MLST scheme.                                       |
| `ST`      | Sequence Type; `-` if no registered ST can be assigned.                            |
| `STATUS`  | Classification of the allelic profile.                                             |
| `SCORE`   | Algorithmic matching score (0–100), not genome identity or statistical confidence. |
| `ALLELES` | Locus-allele combinations, separated by semicolons.                                |

Example (schematic):

```text
sample_001    efaecium    <ST>    <STATUS>    <SCORE>    adk(1);atpA(1);ddl(1);gdh(1);gyd(1);purK(1);pstS(1)
```

The scoring system assigns:

| Points  | Match type                     |
| ------- | ------------------------------ |
| `+90/N` | Exact allele match             |
| `+63/N` | Novel full-length allele match |
| `+18/N` | Partial allele match           |
| `0`     | Missing allele                 |
| `+10`   | Match to a known ST profile    |

Here, `N` is the number of loci in the scheme.

### 5.2 STATUS interpretation

| STATUS    | Meaning                                                                         |
| --------- | ------------------------------------------------------------------------------- |
| `PERFECT` | Exact matches to a known ST profile.                                            |
| `NOVEL`   | Alleles are identified, but the profile does not correspond to a registered ST. |
| `NONE`    | No allele matches were found.                                                   |
| `MIXED`   | At least one locus has multiple alleles.                                        |
| `MISSING` | At least one locus is missing.                                                  |
| `BAD`     | None of the preceding categories apply and the score is below 70.               |
| `OK`      | None of the preceding categories apply and the profile is otherwise acceptable. |

Some STATUS categories are still under development and may change between software versions; `PERFECT`, `NOVEL`, `NONE` and `MIXED` are documented as stable categories.

### 5.3 Allele symbols and thresholds

| Symbol | Meaning                                                | Length       | Identity    |
| ------ | ------------------------------------------------------ | ------------ | ----------- |
| `n`    | Exact match to known allele `n`.                       | 100%         | 100%        |
| `~n`   | Full-length novel allele similar to known allele `n`.  | 100%         | ≥ `--minid` |
| `n?`   | Partial match to known allele `n`.                     | ≥ `--mincov` | ≥ `--minid` |
| `-`    | Allele not detected or below the reporting thresholds. | < `--mincov` | < `--minid` |
| `n,m`  | Multiple alleles detected for the same locus.          | —            | —           |

### 5.4 Interpreting an MLST profile

- **ST is a seven-locus profile label, not a phylogeny.** Isolates with the same ST share the same alleles at these loci, but this does not establish close whole-genome relatedness.
- **A complete profile may have no registered ST.** Seven identified alleles can form a combination not yet registered in PubMLST; the ST may therefore be `-` and the status `NOVEL`.
- **Inspect `~`, `?` and `-`.** They indicate novel full-length alleles, partial matches and missing alleles, respectively. Investigate these before interpreting an ST assignment.
- **Missing `pstS`.** This locus is part of the standard *E. faecium* scheme. Deletions have been reported in some strains, but a missing call can also result from assembly fragmentation or sequence problems. Check the assembly and underlying sequence before concluding that the isolate lacks the locus.
- **Multiple alleles (`n,m`).** These may indicate a mixed or contaminated sample, duplicated regions or multiple copies of a homologous sequence; investigate rather than assuming contamination.
- **Novel alleles.** Submit new alleles to PubMLST for allele number assignment. Extract their sequences with:

```bash
mlst --scheme efaecium --novel results/novel_alleles.fasta "$FNA"
```

### 5.5 Inspecting the results

```bash
# Display the full table.
column -t -s $'\t' results/mlst.tsv

# Extract ST and sample identifier from the recommended --full output.
cut -f1,3 results/mlst.tsv

# Extract sample name, ST and STATUS.
cut -f1-4 results/mlst.tsv

# Extract the allelic profiles (sixth column with --full).
cut -f6 results/mlst.tsv
```

For the headerless default output, use `cut -f3` for ST and `cut -f4-` for the allele columns.

---

## 6. Common problems

| Problem                             | Cause and solution                                                                                                                             |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `mlst: command not found`           | Environment is not active. Run `conda activate mlst`.                                                                                          |
| Scheme is `-` and no ST appears     | No scheme matched. Try `--scheme efaecium` and check the organism and assembly.                                                                |
| ST is `-` but alleles are present   | The profile may contain novel (`~`), partial (`?`) or missing (`-`) alleles, or may not match a registered ST. Inspect the profile and STATUS. |
| `pstS` is missing                   | Check for a genuine deletion, assembly fragmentation or a sequence problem before interpreting it biologically.                                |
| `--legacy` gives an error           | `--legacy` requires `--scheme`.                                                                                                                |
| Output file is empty                | Check the output path and input variable. Use `--outfile` or redirect stdout with `>`, and verify `$FNA`.                                      |
| `.faa` or `.gff3` supplied as input | These are not valid input formats. Use assembled nucleotide FASTA (`.fna`) or GenBank (`.gbff`).                                               |

---

## 7. Citation

When using `mlst`, cite the software and the PubMLST database:

> Seemann T. *mlst.* GitHub: https://github.com/tseemann/mlst

> Jolley KA, Bray JE, Maiden MCJ. *Open-access bacterial population genomics: BIGSdb software, the PubMLST.org website and their applications.* Wellcome Open Res. 2018;3:124. doi:10.12688/wellcomeopenres.14826.1

For the *E. faecium* scheme:

> Homan WL, Tribe D, Poznanski S, et al. *Multilocus sequence typing scheme for Enterococcus faecium.* J Clin Microbiol. 2002;40(6):1963–1971.

Also report the software version (`mlst --version`) and PubMLST snapshot date.

Repository: https://github.com/tseemann/mlst  
Database: https://pubmlst.org/efaecium

---

**Verify before the class (run the complete workflow once):**

- [ ] `mlst --list` includes `efaecium`.
- [ ] The Bakta `.fna` and `.gbff` files give the same result.
- [ ] The actual ST and alleles have been checked for the example genome, including any `~`, `?` or `-` symbols. Replace schematic output with real results if appropriate.
- [ ] Default `--minid`, `--mincov` and `--minscore` values and option names have been checked using `mlst --help`.
- [ ] `--legacy`, `--csv` and `--json` have been tested with the installed version.
- [ ] The SPAdes assembly example has been tested or adapted to the assembler used.
