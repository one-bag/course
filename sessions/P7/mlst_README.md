# MLST: sequence typing of *Enterococcus faecium*

Practical guide to running `mlst` on a Shovill assembly and its corresponding complete genome, and comparing their sequence types.

---

## Contents

- [MLST: sequence typing of *Enterococcus faecium*](#mlst-sequence-typing-of-enterococcus-faecium)
  - [Contents](#contents)
  - [1. What does `mlst` do?](#1-what-does-mlst-do)
    - [Before starting: identify the matching assemblies](#before-starting-identify-the-matching-assemblies)
  - [2. Activate and verify the preinstalled environment](#2-activate-and-verify-the-preinstalled-environment)
  - [3. Input files](#3-input-files)
  - [4. Run `mlst` on both assemblies](#4-run-mlst-on-both-assemblies)
    - [4.1 Set up the paths](#41-set-up-the-paths)
    - [4.2 Run on the Shovill assembly](#42-run-on-the-shovill-assembly)
    - [4.3 Run on the complete genome](#43-run-on-the-complete-genome)
  - [5. Compare and inspect the results](#5-compare-and-inspect-the-results)
    - [5.1 Interpreting profiles across assemblies](#51-interpreting-profiles-across-assemblies)
    - [5.2 Inspecting the results](#52-inspecting-the-results)
      - [Interpretation of `mlst` Results (`mlst.tsv`)](#interpretation-of-mlst-results-mlsttsv)
    - [5.2 Inspecting your own the results](#52-inspecting-your-own-the-results)
  - [6. Citation and reproducibility](#6-citation-and-reproducibility)
  - [More Information](#more-information)
    - [Installation on another machine](#installation-on-another-machine)
    - [Other input formats and data types](#other-input-formats-and-data-types)
    - [Other commands and options](#other-commands-and-options)
    - [Output formats and interpretation](#output-formats-and-interpretation)
      - [`STATUS`](#status)
      - [Allele symbols](#allele-symbols)
      - [Interpreting a profile](#interpreting-a-profile)
    - [Common problems](#common-problems)

---

## 1. What does `mlst` do?

`mlst` (Torsten Seemann) scans assembled genomes against PubMLST typing schemes to assign a **Sequence Type (ST)** using Multilocus Sequence Typing. Each scheme defines housekeeping gene loci; each distinct sequence is assigned an allele number, and the combination of alleles defines the ST.

The *E. faecium* scheme is `efaecium` and uses seven loci: `adk`, `atpA`, `ddl`, `gdh`, `gyd`, `purK` and `pstS`.

MLST provides a standardized lineage label, but an ST is not a phylogeny: isolates with the same ST can still differ substantially elsewhere in their genomes. MLST does not identify antimicrobial resistance genes or plasmid types. Also, `mlst` searches every sequence supplied to it and does not automatically exclude plasmids.

### Before starting: identify the matching assemblies

Use the course sheet to identify the Shovill assembly and complete genome that correspond to the same strain:

<a href="https://docs.google.com/spreadsheets/d/1g90DSIxnXKAhxLUkkhcUFDC1QgYH6moRIi0QYjiAXFE/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet</a>.

## 2. Activate and verify the preinstalled environment

The `mlst` Conda environment is already installed on the course machine. Activate it and verify that the tool and the *E. faecium* scheme are available:

```bash
conda activate mlst

mlst --help
mlst --version
mlst --info
mlst --list | tr ' ' '\n' | grep -i efaecium
```

`--info` reports scheme information, including loci, allele and ST counts, and database dates. Confirm that `efaecium` appears in the list. Installation instructions for a new machine are in [More Information](#installation-on-another-machine).

## 3. Input files

For a fair comparison, use the assembled nucleotide sequences (`.fasta` for Shovill and `.fna` for the complete genome). The same `efaecium` scheme and default thresholds will be used for both runs.

`mlst` also accepts GenBank and EMBL files, but their annotations are not used to determine alleles. Protein FASTA (`.faa`) and standalone annotation files (`.gff3`) are not valid input. FASTQ reads must be assembled before running MLST; see [Other input formats and data types](#other-input-formats-and-data-types).

## 4. Run `mlst` on both assemblies

### 4.1 Set up the paths

```bash
SHOVILL_ID="your-shovill"
COMPLETE_ID="your-complete"

SHOVILL_GENOME="/home/biouser3/course/shared/data/p7/shovill_genomes/${SHOVILL_ID}_shovill.fasta"
COMPLETE_GENOME="/home/biouser3/course/shared/data/p7/complete_genomes/${COMPLETE_ID}/${COMPLETE_ID}.fna"

WORK_DIR="/home/biouser3/course/users/your-folder/work"
RESULTS_DIR="/home/biouser3/course/users/your-folder/results/mlst"
SHOVILL_OUT="$RESULTS_DIR/shovill_${SHOVILL_ID}"
COMPLETE_OUT="$RESULTS_DIR/complete_${COMPLETE_ID}"
mkdir -p "$WORK_DIR" "$SHOVILL_OUT" "$COMPLETE_OUT"
cd "$WORK_DIR"
```

Check that both input files exist:

```bash
ls -lh "$SHOVILL_GENOME" "$COMPLETE_GENOME"
```

### 4.2 Run on the Shovill assembly

```bash
mlst \
  --full \
  --scheme efaecium \
  --label "$SHOVILL_ID" \
  --outfile "$SHOVILL_OUT/mlst.tsv" \
  "$SHOVILL_GENOME"
```

### 4.3 Run on the complete genome

Run this separately from the Shovill command so that a failure in one analysis does not prevent starting the other.

```bash
mlst \
  --full \
  --scheme efaecium \
  --label "$COMPLETE_ID" \
  --outfile "$COMPLETE_OUT/mlst.tsv" \
  "$COMPLETE_GENOME"
```

Both commands use the same scheme and default identity, coverage and scheme-selection thresholds. `--full` requests the detailed tabular output, `--scheme` selects *E. faecium*, `--label` gives the sample a concise identifier and `--outfile` saves the result. See [Other commands and options](#other-commands-and-options) for alternatives.

## 5. Compare and inspect the results

First, we will interpret the results for the reference genome `GCF_040372185.1` and its Shovill assembly.

### 5.1 Interpreting profiles across assemblies

Compare the two rows, focusing on `ST`, `STATUS` and the seven-locus `ALLELES` profile:

- **Same ST and alleles:** both assemblies support the same MLST profile.
- **Same alleles but no registered ST:** the profile may be new to the PubMLST database; inspect `STATUS` and any allele symbols.
- **A partial (`?`) or missing (`-`) allele in only one assembly:** fragmentation or sequence quality may have affected locus recovery. Check the contigs and the input sequences before drawing a biological conclusion.
- **Different alleles or multiple alleles at a locus:** investigate the sequence and assembly. Possible explanations include a fragmented locus, mixed sample, duplicated homologous sequence or other assembly issue; the output alone does not distinguish these causes.

An identical ST does not mean that the two assemblies are identical across the genome. MLST compares only the scheme loci. See [Output formats and interpretation](#output-formats-and-interpretation) for allele symbols and `STATUS` definitions.

### 5.2 Inspecting the results

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/mlst/shovill_contigs.fa/mlst.tsv"
```

```text
FILE        SCHEME    ST  STATUS   SCORE  ALLELES
contigs.fa  efaecium  80  PERFECT  100    atpA(9);ddl(1);gdh(1);purK(1);gyd(12);pstS(1);adk(1)
```

```bash
# The same for the complete genome results.
column -t -s $'\t' "/home/biouser3/course/users/juse/results/mlst/complete_GCF_058071585.1/mlst.tsv"
```

```text
FILE             SCHEME    ST  STATUS   SCORE  ALLELES
GCF_058071585.1  efaecium  80  PERFECT  100    atpA(9);ddl(1);gdh(1);purK(1);gyd(12);pstS(1);adk(1)
```

For each run, check:

- `ST` and `STATUS` are recorded for the sample.
- Any symbols such as `~`, `?`, `-` or comma-separated allele calls are understood before interpreting the result.
  
#### Interpretation of `mlst` Results (`mlst.tsv`)

When comparing the MLST profiles obtained from the short-read assembly (**Shovill**, `contigs.fa`) and the **closed reference genome** (`GCF_058071585.1`), both assemblies yield **100% concordant results**:

* **1. Scheme and Sequence Type (`SCHEME` and `ST`):**
  * Both assemblies are assigned to the **`efaecium`** (*Enterococcus faecium*) MLST scheme and belong to **Sequence Type 80 (`ST80`)**, a well-known hospital-adapted lineage often associated with vancomycin resistance (VRE).
  * Both runs show `STATUS = PERFECT` and `SCORE = 100`, with no partial (`?`), novel (`~`), or missing (`-`) allele symbols.
  * All **7 housekeeping loci** are recovered identically in both assemblies: `atpA(9);ddl(1);gdh(1);purK(1);gyd(12);pstS(1);adk(1)`.

* **2. Impact of Assembly Quality on MLST:**
  * Unlike plasmid reconstruction (where short-read fragmentation split large mobile elements), **Shovill fragmentation did not affect MLST typing**. Because the 7 housekeeping genes are chromosomal, conserved, and relatively short, every locus was completely and accurately assembled within individual contigs, providing the same typing resolution as the closed reference genome.

### 5.2 Inspecting your own the results

```bash
column -t -s $'\t' "$SHOVILL_OUT/mlst.tsv"
column -t -s $'\t' "$COMPLETE_OUT/mlst.tsv"
```

Try to answer the following questions:

1. **Scheme and Sequence Type (`SCHEME` and `ST`):** Are both assemblies assigned to the same MLST scheme and Sequence Type (`ST`), or is either reported as untyped (`-`)?
2. **Quality and Completeness (`STATUS` and `SCORE`):** Do both runs achieve a `PERFECT` status with a score of `100`, or is there a drop in confidence in the short-read assembly?
3. **Allelic Profile Consistency (`ALLELES`):** Are all seven housekeeping loci recovered with identical allele numbers in both files?
4. **Assembly Artifacts:** Do any allele symbols appear in the Shovill output, such as partial matches (`?`), novel alleles (`~`), missing loci (`-`), or multiple alleles (`,`), that are absent in the closed genome?
5. **Biological vs. Technical Conclusions:** Based on these results, did contig fragmentation in the Shovill assembly affect core-genome MLST typing, and does an identical `ST` guarantee that both assemblies are identical outside these seven loci?

## 6. Citation and reproducibility

When using `mlst`, cite the software and PubMLST:

> Seemann T. *mlst.* GitHub: <https://github.com/tseemann/mlst>

> Jolley KA, Bray JE, Maiden MCJ. *Open-access bacterial population genomics: BIGSdb software, the PubMLST.org website and their applications.* Wellcome Open Res. 2018;3:124. doi:10.12688/wellcomeopenres.14826.1

For the *E. faecium* scheme:

> Homan WL, Tribe D, Poznanski S, et al. *Multilocus sequence typing scheme for Enterococcus faecium.* J Clin Microbiol. 2002;40(6):1963–1971.

Report the `mlst` version (`mlst --version`) and PubMLST snapshot/database date (`mlst --info`).

Repository: <https://github.com/tseemann/mlst> · Database: <https://pubmlst.org/efaecium>

## More Information

### Installation on another machine

`mlst` is available through Bioconda and installs its dependencies, including BLAST and Perl modules. On a new Linux or macOS machine, create the environment with:

```bash
conda create -y -c conda-forge -c bioconda -n mlst mlst
conda activate mlst
```

On Windows, use WSL2 (Ubuntu). The PubMLST schemes are bundled with the Conda package, so no separate database download is required. The database snapshot depends on the package version.

### Other input formats and data types

`mlst` accepts assembled nucleotide sequences in FASTA, GenBank or EMBL format, including gzip-, bzip2- or zip-compressed files.

| File             | Usable? | Notes                                                             |
| ---------------- | ------- | ----------------------------------------------------------------- |
| `.fna`, `.fasta` | Yes     | Assembled nucleotide sequences; recommended for this comparison.  |
| `.gbff`          | Yes     | GenBank sequence file; annotations are not used for allele calls. |
| `.faa`           | No      | Protein sequences, not nucleotide input.                          |
| `.gff3`          | No      | Standalone annotation file, not a genome sequence.                |
| FASTQ reads      | No      | Assemble the reads first.                                         |

GenBank and EMBL files are converted internally to FASTA using `any2fasta`. The tool searches all sequences supplied, including plasmid records; use a chromosome-only FASTA if chromosome-only analysis is required.

Example using a Bakta GenBank file for the same complete genome:

```bash
GBFF="${COMPLETE_GENOME%.fna}.gbff"
mlst --full --scheme efaecium --label "$COMPLETE_ID" \
  --outfile "$COMPLETE_OUT/mlst_genbank.tsv" "$GBFF"
```

The GenBank and FASTA results should match if they contain exactly the same nucleotide sequences.

For Illumina paired-end reads, assemble them first using a separate assembler such as SPAdes; SPAdes is not part of `mlst`.

```bash
# Example only: install SPAdes separately if it is not available.
conda install -n mlst -c conda-forge -c bioconda spades

spades.py --isolate \
  -1 reads_R1.fastq.gz \
  -2 reads_R2.fastq.gz \
  -o spades_out

mlst --full --scheme efaecium --label sample \
  --outfile "$RESULTS_DIR/mlst_reads.tsv" \
  spades_out/contigs.fasta
```

Fragmented assemblies may split a locus between contigs, resulting in a partial match or missing allele.

### Other commands and options

The practical uses a fixed scheme and detailed output. Other options include:

| Option                 | Function                                                                                        |
| ---------------------- | ----------------------------------------------------------------------------------------------- |
| `--scheme`             | Forces a specific PubMLST scheme.                                                               |
| `--info`               | Reports available scheme information, including loci, allele and ST counts, and database dates. |
| `--list`, `--longlist` | Lists available schemes; `--longlist` also lists their loci.                                    |
| `--full`               | Reports `FILE`, `SCHEME`, `ST`, `STATUS`, `SCORE` and `ALLELES`.                                |
| `--legacy`             | Produces a header and one column per locus; requires `--scheme`.                                |
| `--label`              | Uses a custom sample identifier instead of the input path; single input only.                   |
| `--nopath`             | Removes directory paths from filenames in the output.                                           |
| `--outfile`            | Writes the tabular output to a file instead of standard output.                                 |
| `--csv`                | Produces comma-separated output; compatible with `--full` and `--legacy`.                       |
| `--json`               | Writes results in JSON format.                                                                  |
| `--novel`              | Saves identified novel full-length allele sequences to FASTA.                                   |
| `--threads`            | Number of BLAST threads; default is 1.                                                          |
| `--quiet`              | Suppresses messages written to stderr.                                                          |
| `--fofn`               | Reads input genome paths from a file, one path per line.                                        |
| `--minid`              | Minimum nucleotide identity for reporting similar novel or partial alleles; default is 95%.     |
| `--mincov`             | Minimum reference-allele coverage for reporting a partial allele; default is 50%.               |
| `--minscore`           | Minimum score (0–100) for automatic scheme selection; default is 50.                            |

Automatic scheme detection selects the best match according to the allelic matching score. When the organism is known, specifying `--scheme efaecium` makes the scheme explicit. Keep thresholds at their defaults unless there is a specific justification for changing them; check `mlst --help` for the installed version.

Examples:

```bash
# Automatic scheme detection
mlst --full --label "$COMPLETE_ID" \
  --outfile "$COMPLETE_OUT/mlst_auto.tsv" "$COMPLETE_GENOME"

# Legacy output (requires an explicit scheme)
mlst --legacy --scheme efaecium --label "$COMPLETE_ID" \
  --outfile "$COMPLETE_OUT/mlst_legacy.tsv" "$COMPLETE_GENOME"

# Batch processing; one output row per input genome
mlst --full --scheme efaecium --nopath \
  /path/to/genomes/*.fna \
  --outfile "$RESULTS_DIR/mlst_all.tsv"
```

### Output formats and interpretation

The default output is a headerless TSV row per genome, with the file, scheme, ST and one allele column per locus. The recommended `--full` format has six columns:

| Column    | Meaning                                                                            |
| --------- | ---------------------------------------------------------------------------------- |
| `FILE`    | Input filename or identifier supplied with `--label`.                              |
| `SCHEME`  | Assigned or explicitly selected MLST scheme.                                       |
| `ST`      | Sequence Type; `-` if no registered ST can be assigned.                            |
| `STATUS`  | Classification of the allelic profile.                                             |
| `SCORE`   | Algorithmic matching score (0–100), not genome identity or statistical confidence. |
| `ALLELES` | Locus-allele combinations separated by semicolons.                                 |

#### `STATUS`

| Status    | Meaning                                                                         |
| --------- | ------------------------------------------------------------------------------- |
| `PERFECT` | Exact matches to a known ST profile.                                            |
| `NOVEL`   | Alleles are identified, but the profile is not a registered ST.                 |
| `NONE`    | No allele matches were found.                                                   |
| `MIXED`   | At least one locus has multiple alleles.                                        |
| `MISSING` | At least one locus is missing.                                                  |
| `BAD`     | None of the preceding categories apply and the score is below 70.               |
| `OK`      | None of the preceding categories apply and the profile is otherwise acceptable. |

Some status categories may change between software versions; check the documentation for the installed release.

#### Allele symbols

| Symbol | Meaning                                                |
| ------ | ------------------------------------------------------ |
| `n`    | Exact match to known allele `n`.                       |
| `~n`   | Full-length novel allele similar to known allele `n`.  |
| `n?`   | Partial match to known allele `n`.                     |
| `-`    | Allele not detected or below the reporting thresholds. |
| `n,m`  | Multiple alleles detected for the same locus.          |

The partial-allele and novel-allele calls depend on the `--mincov` and `--minid` thresholds.

#### Interpreting a profile

- An ST is a seven-locus profile label, not a phylogeny.
- A complete allele profile may not correspond to a registered ST; inspect the `STATUS` and allele calls.
- The `pstS` locus is part of the standard *E. faecium* scheme. If it is missing, check for a genuine deletion, assembly fragmentation or a sequence issue.
- Multiple alleles at a locus may indicate a mixed sample, duplicated region or multiple copies of a homologous sequence. Investigate rather than assuming contamination.
- Submit novel alleles to PubMLST for allele-number assignment. The `--novel` option can save full-length novel allele sequences.

For the full output, extract columns with:

```bash
# Sample, ST and STATUS
cut -f1-4 "$SHOVILL_OUT/mlst.tsv"

# Allelic profile
cut -f6 "$SHOVILL_OUT/mlst.tsv"
```

For headerless default output, use `cut -f3` for the ST and `cut -f4-` for allele columns.

### Common problems

| Problem                             | Cause or solution                                                                                                            |
| ----------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `mlst: command not found`           | The environment is not active; run `conda activate mlst`.                                                                    |
| Scheme is `-` and no ST appears     | Try `--scheme efaecium` and check the organism and assembly.                                                                 |
| ST is `-` but alleles are present   | The profile may contain novel, partial or missing alleles, or may not match a registered ST. Inspect `ALLELES` and `STATUS`. |
| `pstS` is missing                   | Check for a true deletion, assembly fragmentation or sequence problem.                                                       |
| `--legacy` gives an error           | `--legacy` requires `--scheme`.                                                                                              |
| Output file is empty                | Check the input path and output path; verify the genome file exists.                                                         |
| `.faa` or `.gff3` supplied as input | Use assembled nucleotide FASTA (`.fna`) or a GenBank/EMBL sequence file.                                                     |

