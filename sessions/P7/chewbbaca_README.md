# chewBBACA: cgMLST allele calling in *Enterococcus faecium*

Practical guide to comparing the cgMLST profiles of a Shovill assembly and its corresponding complete genome.

---

## Contents

- [chewBBACA: cgMLST allele calling in *Enterococcus faecium*](#chewbbaca-cgmlst-allele-calling-in-enterococcus-faecium)
  - [Contents](#contents)
  - [1. What does chewBBACA do?](#1-what-does-chewbbaca-do)
    - [Before starting: identify the matching assemblies](#before-starting-identify-the-matching-assemblies)
    - [chewBBACA vs. MLST](#chewbbaca-vs-mlst)
  - [2. Activate and verify the preinstalled environment](#2-activate-and-verify-the-preinstalled-environment)
  - [3. Input files](#3-input-files)
  - [4. Run allele calling on both assemblies](#4-run-allele-calling-on-both-assemblies)
    - [4.1 Set up paths and the input list](#41-set-up-paths-and-the-input-list)
    - [4.2 Run the complete allele-calling workflow](#42-run-the-complete-allele-calling-workflow)
    - [4.3 Optional: evaluate the schema and allele calls](#43-optional-evaluate-the-schema-and-allele-calls)
  - [5. Compare and inspect the results of a given example](#5-compare-and-inspect-the-results-of-a-given-example)
    - [Inspect your own results](#inspect-your-own-results)
  - [6. Citation and reproducibility](#6-citation-and-reproducibility)
  - [More Information](#more-information)
    - [Installation on another machine](#installation-on-another-machine)
    - [Preparing a schema from cgMLST.org](#preparing-a-schema-from-cgmlstorg)
    - [Alternative: Chewie-NS](#alternative-chewie-ns)
    - [Other workflows and options](#other-workflows-and-options)
      - [Extra output files](#extra-output-files)
      - [Several genomes and cgMLST extraction](#several-genomes-and-cgmlst-extraction)
      - [Sequencing reads](#sequencing-reads)
      - [Several genomes: extract the cgMLST (optional)](#several-genomes-extract-the-cgmlst-optional)
      - [Useful `AlleleCall` options](#useful-allelecall-options)
      - [Protecting a shared schema](#protecting-a-shared-schema)
    - [Output files and interpretation](#output-files-and-interpretation)
      - [Main output files](#main-output-files)
      - [`results_alleles.tsv`](#results_allelestsv)
      - [Classifications](#classifications)
      - [`results_statistics.tsv` and `results_contigsInfo.tsv`](#results_statisticstsv-and-results_contigsinfotsv)
      - [Interpreting profiles](#interpreting-profiles)
    - [Common problems](#common-problems)

---

## 1. What does chewBBACA do?

chewBBACA ("BSR-Based Allele Calling Algorithm") is a software suite for creating, running and evaluating gene-by-gene typing schemes, including core genome MLST (**cgMLST**) and whole genome MLST (**wgMLST**). It compares genome genes with a schema (a collection of loci and their known alleles) and assigns an allele number or a classification to each locus. An allelic profile can contain more than 1,000 loci, compared with seven loci in classical MLST.

In this practical, we use **allele calling** (`AlleleCall`) to compare a Shovill assembly with the matching complete genome. chewBBACA predicts genes, compares them with the schema alleles and reports the result for each locus.

- chewBBACA does not detect plasmids or resistance genes. In a closed genome, `results_contigsInfo.tsv` can show which molecule contains each locus.
- The schema defines the loci being typed; chewBBACA does not select or verify the species for you.
- A single genome gives an allelic profile, not a measure of relatedness. Comparisons and distance interpretation require multiple genomes and a suitable threshold for the organism and schema.

### Before starting: identify the matching assemblies

Use the course sheet to identify the Shovill assembly and complete genome that correspond to the same strain:

<a href="https://docs.google.com/spreadsheets/d/1g90DSIxnXKAhxLUkkhcUFDC1QgYH6moRIi0QYjiAXFE/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet</a>.

### chewBBACA vs. MLST

|                                          | MLST                                                | chewBBACA                                                                                |
| ---------------------------------------- | --------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Main question                            | What is the sequence type (ST) of the isolate?      | What is the allelic profile of the isolate across a defined set of loci?                 |
| Number of loci analyzed                  | Typically 7 housekeeping genes                      | Hundreds to thousands, depending on the scheme (cgMLST or wgMLST)                        |
| Typing approach                          | Allele-based typing                                 | Allele-based typing                                                                      |
| Uses predefined schemes                  | Yes                                                 | Yes                                                                                      |
| Identifies alleles                       | Yes                                                 | Yes                                                                                      |
| Assigns sequence types (STs)             | Yes                                                 | Not inherently; ST assignment requires an appropriate scheme and compatible nomenclature |
| Supports cgMLST                          | No                                                  | Yes                                                                                      |
| Supports wgMLST                          | No                                                  | Yes                                                                                      |
| Creates custom typing schemes            | No                                                  | Yes                                                                                      |
| Detects novel alleles                    | Can identify new alleles requiring database updates | Yes; can identify and assign new allele identifiers within a schema                      |
| Compares isolates using allelic profiles | Limited to the loci included in the scheme          | Yes, across all loci in the selected scheme                                              |
| Generates allelic distance matrices      | Not a standard function                             | Yes                                                                                      |
| Supports population structure analysis   | Limited information from the MLST profile           | Provides allele-based data for downstream clustering and phylogenetic analysis           |

## 2. Activate and verify the preinstalled environment

The `chewbbaca` environment and the adapted *E. faecium* schema are already available on the course machine. The schema path is:

```bash
conda activate chewbbaca
# Set the schema path for your own user folder if you copied it there:
SCHEMA="/home/biouser3/course/shared/data/p7/chewbbaca_db/efaecium_schema"
```

Verify the installation and confirm that the prepared schema is present:

```bash
chewBBACA.py -h
chewBBACA.py AlleleCall -h
conda list chewbbaca
ls "$SCHEMA" | head
```

More details on installing chewBBACA, preparing the schema and the Chewie-NS alternative are in [More Information](#more-information).

## 3. Input files

Use nucleotide assemblies in FASTA format: `.fasta` for the Shovill assembly and `.fna` for the complete genome. Bakta annotations are not used by chewBBACA.

| File             | Used? | Reason                                                             |
| ---------------- | ----- | ------------------------------------------------------------------ |
| `.fna`, `.fasta` | Yes   | Assembled nucleotide sequences.                                    |
| `.faa`           | No    | Protein sequences; chewBBACA predicts genes from nucleotide input. |
| `.gff3`          | No    | Standalone annotation file.                                        |
| `.gbff`          | No    | This practical uses nucleotide FASTA input.                        |
| FASTQ reads      | No    | Assemble reads before allele calling.                              |

`AlleleCall -i` accepts a folder containing FASTA files or a text file with one genome path per line. This guide uses a path list so the two assemblies can be analysed together.

## 4. Run allele calling on both assemblies

### 4.1 Set up paths and the input list

Replace `your-folder`, `your-shovill` and `your-complete` with the course user directory and matching assembly identifiers.

```bash
SHOVILL_ID="your-shovill"
COMPLETE_ID="your-complete"

SHOVILL_GENOME="/home/biouser3/course/shared/data/p7/shovill_genomes/${SHOVILL_ID}_shovill.fasta"
COMPLETE_GENOME="/home/biouser3/course/shared/data/p7/complete_genomes/${COMPLETE_ID}/${COMPLETE_ID}.fna"

WORK_DIR="/home/biouser3/course/users/your-folder/work"
RESULTS_DIR="/home/biouser3/course/users/your-folder/results/chewbbaca"
GENOMES_LIST="$WORK_DIR/genomes_shovill_and_complete.txt"
RUN_OUT="$RESULTS_DIR/allele_calls_${SHOVILL_ID}_${COMPLETE_ID}"
cd "$WORK_DIR"

mkdir -p "$WORK_DIR" "$RESULTS_DIR"
printf '%s\n' "$SHOVILL_GENOME" "$COMPLETE_GENOME" > "$GENOMES_LIST" # Generate the input list for AlleleCall.

ls -lh "$SHOVILL_GENOME" "$COMPLETE_GENOME"
cat "$GENOMES_LIST"
```

### 4.2 Run the complete allele-calling workflow

The following command analyses both genomes in the same run using the course schema and chewBBACA's default calling mode and thresholds. It also writes files for inferred alleles, missing/unclassified loci and masked profiles.

```bash
chewBBACA.py AlleleCall \
  -i "$GENOMES_LIST" \
  -g "$SCHEMA" \
  -o "$RUN_OUT" \
  --no-inferred \
  --output-novel \
  --output-missing \
  --output-masked \
  --cpu 4
```

`AlleleCall` may add newly inferred alleles to the schema. We use the `--no-inferred` option to prevent the schema to be modified; see [Other workflows and options](#other-workflows-and-options) for safe alternatives when sharing a schema.

### 4.3 Optional: evaluate the schema and allele calls

chewBBACA provides two separate evaluation tools depending on whether you want to inspect the reference schema itself or the allele-calling results of a specific dataset:

* **`SchemaEvaluator` (run once per static schema):** Evaluates only the reference schema (`$SCHEMA`), independently of any analyzed genomes. Because the course schema is static, and `--no-inferred` in `AlleleCall` prevents new alleles from being added to it, you only need to run this command **once** (or skip it if it has already been generated for the course). Re-running it for different genomes would produce identical results.
  * **Information provided:** Generates an interactive HTML report summarizing global schema properties, including locus sequence length distributions, allele length statistics (mode, minimum, maximum, and length outliers), allele diversity per locus, and counts of conserved versus variable loci.

```bash
# NOT NECESSARY TO EXECUTE FOR THIS PRACTICAL (only needed once per static schema).
chewBBACA.py SchemaEvaluator \
  -g "$SCHEMA" \
  -o "$RESULTS_DIR/schema_evaluator" \
  --cpu 4
```

* **`AlleleCallEvaluator` (run per dataset with a unique identifier):** Evaluates the output directory of a specific `AlleleCall` run (`$RUN_OUT`) against `$SCHEMA`. Because each run analyzes different genomes or assembly combinations, you must append a unique run identifier to the output path (`$EVAL_OUT`, such as `allele_call_evaluator_${SHOVILL_ID}_${COMPLETE_ID}`) so that previous reports are not overwritten and each dataset keeps its own evaluation directory.
  * **Information provided:** Creates an interactive HTML report detailing allele classification counts per genome—such as exact matches (`EXC`), inferred alleles (`INF`), paralogous loci (`NIPH`/`NIPHEM`), loci truncated at contig boundaries (`PLOT3`/`PLOT5`/`LOTSC`), length anomalies (`ALM`/`ASM`), and missing loci (`LNF`). When multiple genomes are included, it also provides profile comparison metrics (such as shared loci and core-genome completeness across samples), which is particularly useful for comparing fragmented `Shovill` drafts against `complete` assemblies.

```bash
EVAL_OUT="$RESULTS_DIR/allele_call_evaluator_${SHOVILL_ID}_${COMPLETE_ID}"

chewBBACA.py AlleleCallEvaluator \
  -i "$RUN_OUT" \
  -g "$SCHEMA" \
  -o "$EVAL_OUT" \
  --cpu 4
```

> **Tip for multi-genome or mixed-assembly lists:** If you pass an input list containing many genomes or a mix of `Shovill` and `complete` assemblies, replace individual sample IDs in both `$RUN_OUT` and `$EVAL_OUT` with a descriptive batch label—for example, `BATCH_ID="all_samples"` (`$RESULTS_DIR/allele_calls_all_samples` and `$RESULTS_DIR/allele_call_evaluator_all_samples`)—to keep directory names clean and prevent overwriting single-pair runs.

Open `allelecall_report.html` in a browser. With only one genome, add `--light` to skip the presence/absence matrix, distance matrix and tree.

> **Note on expected console errors: Missing inferred alleles (`Error creating record ...` / `AttributeError`):** Because `AlleleCall` was executed with `--no-inferred`, newly inferred alleles (`INF-*`) were recorded in `results_alleles.tsv` without being written into the shared `$SCHEMA`. When `AlleleCallEvaluator` attempts to extract and align sequences for those specific loci using MAFFT, it cannot find the new allele IDs in the schema and skips their MSA (`Could not determine MSA for 9 loci`). This does **not** abort the creation of the HTML report, distance matrix, and core-genome tree are still generated properly.

## 5. Compare and inspect the results of a given example

The main comparison is in `results_alleles.tsv`: each row is a genome and each locus is a column. The sample identifiers will normally come from the input filenames. You will notice that this files are impossible to read in a terminal because they are wide tables. **Imaigine that you will have two rows, one for shovill assembly and one for the complete genome, but you will have 1423 columns, one for each locus**.

We will inspect the results for the reference genome `GCF_058071585.1` and its Shovill assembly.

```bash
# Probably you will need to use a spreadsheet software to open the file and compare the two rows.:
column -t -s $'\t' "/home/biouser3/course/users/juse/results/chewbbaca/allele_calls_contigs.fa_GCF_058071585.1/results_alleles.tsv" | less -S
column -t -s $'\t' "/home/biouser3/course/users/juse/results/chewbbaca/allele_calls_contigs.fa_GCF_058071585.1/results_contigsInfo.tsv" | less -S
```

For more compact statistics, check `results_statistics.tsv`:

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/chewbbaca/allele_calls_contigs.fa_GCF_058071585.1/results_statistics.tsv"
```

```text
FILE             EXC   INF  PLOT3  PLOT5  LOTSC  NIPH  NIPHEM  ALM  ASM  PAMA  LNF  Invalid CDSs  Classified_CDSs  Total_CDSs
GCF_058071585.1  1385  9    0      0      0      12    0       3    3    0     11   0             1424             3163
contigs          1394  0    0      0      0      1     11      3    3    0     11   0             1424             2918
```

- **1. Identical Core Locus Recovery (`EXC` + `INF`):**
  - Both assemblies recover the exact same **1,394 valid loci** (`1385 EXC + 9 INF` in the closed genome vs. `1394 EXC + 0 INF` in Shovill). Because `GCF_058071585.1` was processed first during the run, chewBBACA inferred 9 novel alleles (`INF`) in memory and immediately matched those same 9 alleles as exact hits (`EXC`) in the Shovill assembly.
- **2. Paralog Collapse in Short-Read Assembly (`NIPH` vs. `NIPHEM`):**
  - The closed genome contains **12 `NIPH`** (non-identical paralogous hits) and **0 `NIPHEM`** (exact-match paralogous hits), whereas Shovill reports **1 `NIPH`** and **11 `NIPHEM`**. Short-read assembly tends to collapse slightly divergent repetitive or paralogous regions into identical copies, converting `NIPH` calls into `NIPHEM`.
- **3. Zero Contig-Boundary Truncations (`PLOT3`, `PLOT5`, `LOTSC`):**
  - No loci were truncated at contig edges (`PLOT3 = 0`, `PLOT5 = 0`, `LOTSC = 0`) in the Shovill assembly. Furthermore, all missing or size-variant loci (`LNF = 11`, `ALM = 3`, `ASM = 3`) are identical across both genomes, confirming they reflect true strain divergence from the schema rather than assembly artifacts.
- **4. Core vs. Accessory Gene Content (`Classified_CDSs` vs. `Total_CDSs`):**
  - **Identical cgMLST typing:** Both assemblies classify the exact same number of schema-related coding sequences (`Classified_CDSs = 1424`) and yield identical masked cgMLST profiles, confirming that the Shovill draft assembly is equally valid for core-genome phylogenetics and outbreak clustering.
  - **Difference in total predicted genes (`3,163` vs. `2,918`):** Prodigal predicts **245 fewer total CDSs** in the Shovill assembly. This drop occurs in the **accessory genome** because short-read assembly collapses multicopy repetitive elements (such as insertion sequences, transposases, and prophages) into single contigs with higher coverage, and breaks or omits small ORFs located at contig boundaries.

An identical profile means that these assemblies have matching calls for the schema loci; it does not prove that the assemblies are identical elsewhere in the genome. See [Output files and interpretation](#output-files-and-interpretation) for classifications and file details.

We can also check the informtion in the `allelecall_report.html`:

> Remember that you will need to change "your/path/to/local/machine" to a folder in your local machine where you want to copy the report.

```bash
scp -r biouser3@bioroom.uv.es:/home/biouser3/course/users/juse/results/chewbbaca/allele_call_evaluator your/path/to/local/machine
```

You can explore the full interactive evaluation report locally by opening [`allelecall_report.html`](./allele_call_evaluator/allelecall_report.html). You will see something similar to the following preview image:

![chewBBACA AlleleCall Evaluation Report Preview](./html_chewbbaca.png)

### Inspect your own results

```bash
# Use "q" lo exit `less` and return to the command prompt.
# Probably you will need to use a spreadsheet software to open the file and compare the two rows.:
column -t -s $'\t' "$RUN_OUT/results_alleles.tsv" | less -S
column -t -s $'\t' "$RUN_OUT/results_contigsInfo.tsv" | less -S
```

For more compact statistics, check `results_statistics.tsv`:

```bash
column -t -s $'\t' "$RUN_OUT/results_statistics.tsv"
```

## 6. Citation and reproducibility

When using chewBBACA, cite:

> Mamede R, Vila-Cerqueira P, Carriço JA, Ramirez M. *chewBBACA 3: lowering the barrier for scalable and detailed whole- and core-genome multilocus sequence typing.* Genome Med. 2026;18:51. doi:10.1186/s13073-026-01625-x

If using a schema from Chewie-NS, also cite:

> Mamede R, Vila-Cerqueira P, Silva M, Carriço JA, Ramirez M. *Chewie Nomenclature Server (chewie-NS): a deployable nomenclature server for easy sharing of core and whole genome MLST schemas.* Nucleic Acids Res. 2021;49:D660–D666. doi:10.1093/nar/gkaa889

For the *E. faecium* cgMLST scheme:

> de Been M, Pinholt M, Top J, et al. *Core genome multilocus sequence typing scheme for high-resolution typing of Enterococcus faecium.* J Clin Microbiol. 2015;53(12):3788–3797. doi:10.1128/JCM.01946-15

Report the chewBBACA version (`conda list chewbbaca`) and the schema source, name and version/download date.

Repository: <https://github.com/B-UMMI/chewBBACA> · Documentation: <https://chewbbaca.readthedocs.io>

## More Information

### Installation on another machine

chewBBACA is available through Conda/Bioconda, which installs dependencies including BLAST, MAFFT, FastTree and Pyrodigal. On a new Linux or macOS machine, create the environment with:

```bash
conda create -y -c conda-forge -c bioconda -n chewbbaca chewbbaca
conda activate chewbbaca
```

On Windows, use WSL2 (Ubuntu). Docker is not required for this practical.

### Preparing a schema from cgMLST.org

The course schema was adapted in advance from the public *E. faecium* cgMLST scheme from de Been et al. (2015), available from [cgMLST.org](https://www.cgmlst.org/ncs). The source scheme has 1,423 loci. There is no need to download or prepare it during the practical.

For reference, the allele archive can be downloaded and adapted on another machine:

```bash
curl -L -A "Mozilla/5.0" \
  -o efaecium_cgMLST_alleles.zip \
  "https://www.cgmlst.org/ncs/schema/991893/alleles/"

unzip -q efaecium_cgMLST_alleles.zip -d efaecium_cgMLST

chewBBACA.py PrepExternalSchema \
  -g efaecium_cgMLST \
  -o efaecium_schema \
  --cpu 4
```

`PrepExternalSchema` validates and adapts external allele files to chewBBACA's schema format. It creates representative alleles and may report invalid loci or alleles. Ridom schemas do not include a Prodigal training file; provide `--ptf` during preparation or allele calling if a specific training file is required.

### Alternative: Chewie-NS

If the species and schema are available from the [Chewie-NS server](https://chewbbaca.online/), the schema can be downloaded in chewBBACA format, including its Prodigal training file:

```bash
chewBBACA.py NSStats -m species
chewBBACA.py NSStats -m schemas --sp <SPECIES_ID>
chewBBACA.py DownloadSchema \
  -sp <SPECIES_ID> \
  -sc <SCHEMA_ID> \
  -o efaecium_schema
```

Replace `<SPECIES_ID>` and `<SCHEMA_ID>` with the identifiers returned by `NSStats`. The destination must be empty or not exist.

### Other workflows and options

#### Extra output files

The practical already requests `--output-novel`, `--output-missing` and `--output-masked` in its main command. Other output flags include:

| Option                  | Output                                                                          |
| ----------------------- | ------------------------------------------------------------------------------- |
| `--output-novel`        | FASTA file with new allele sequences inferred during the run.                   |
| `--output-missing`      | FASTA/TSV files with sequences that led to missing or unclassified locus calls. |
| `--output-masked`       | Profile with special classes replaced by `0` and `INF-` prefixes removed.       |
| `--output-unclassified` | Additional output for unclassified sequences.                                   |

#### Several genomes and cgMLST extraction

When analysing a larger set of genomes, provide a folder or a file of paths to `AlleleCall`. Then use `ExtractCgMLST` to select loci present in a chosen proportion of genomes:

```bash
chewBBACA.py ExtractCgMLST \
  -i "$RUN_OUT/results_alleles.tsv" \
  -o "$RESULTS_DIR/cgmlst_matrix" \
  --t 0.95
```

`--t` sets the proportion of genomes required for a locus to be included in the core. The default thresholds are 0.95, 0.99 and 1. The resulting matrix (for example `cgMLST95.tsv`) can be explored with external tools such as [GrapeTree](https://github.com/achtman-lab/GrapeTree). With one genome, core-genome extraction is not informative.

#### Sequencing reads

chewBBACA accepts assemblies, not FASTQ reads. Assemble Illumina reads first, for example using SPAdes:

```bash
conda install -n chewbbaca -c conda-forge -c bioconda spades
spades.py --isolate \
  -1 reads_R1.fastq.gz \
  -2 reads_R2.fastq.gz \
  -o spades_out

mkdir -p genomes_reads
cp spades_out/contigs.fasta genomes_reads/sample.fasta
chewBBACA.py AlleleCall \
  -i genomes_reads \
  -g "$SCHEMA" \
  -o "$RESULTS_DIR/allele_calls_reads" \
  --cpu 4
```

Fragmented assemblies can have more `PLOT3`, `PLOT5` and `LNF` calls.

#### Several genomes: extract the cgMLST (optional)

With **several** genomes in `genomes/`, `AlleleCall` runs in the same way. Then, `ExtractCgMLST` determines which loci form the **core genome** in that dataset:

In your local machine, copy the `results_alleles.tsv` file from the course machine to your own computer:

```bash
scp -r biouser3@bioroom.uv.es:/home/biouser3/course/users/juse/results/chewbbaca/allele_calls_contigs.fa_GCF_058071585.1 your/path/to/local/machine

# You will need to install chewBBACA in your local machine to run the following command:
# conda create -y -c conda-forge -c bioconda -n chewbbaca chewbbaca

conda activate chewbbaca

chewBBACA.py ExtractCgMLST \
    -i ./allele_calls_contigs.fa_GCF_058071585.1/results_alleles.tsv \
    -o ./allele_calls_contigs.fa_GCF_058071585.1/cgmlst_matrix
```

- `--t`: minimum proportion of genomes that must contain a locus for it to be core (default: 0.95, 0.99, and 1). For example, `--t 0.95`.

The matrix `cgMLST95.tsv` can then be opened in [GrapeTree](https://github.com/achtman-lab/GrapeTree) (not part of chewBBACA) to draw a minimum spanning tree:

```bash
# conda install -n chewbbaca -c bioconda grapetree
# Outside of the virtual machine, in your local machine, run
grapetree # "Load Data" > select cgMLST95.tsv > method MSTreeV2
```

> With a single genome, `ExtractCgMLST` is not informative: the "core genome" is just the loci found in that genome.
> With two genomes, the visualization is trivial: the MSTreeV2 will show a single branch connecting the two profiles.

![GrapeTree Visualization for Shovill and Complete Genomes](./grapetree.png)

> We also performed the analysis for all the genomes in the course folder. If you want the folder please download it from: 

```bash
scp -r biouser3@bioroom.uv.es:/home/biouser3/course/users/juse/results/chewbbaca/allele_calls_all_samples your/path/to/local/machine

# You will need to install chewBBACA in your local machine to run the following command:
# conda create -y -c conda-forge -c bioconda -n chewbbaca chewbbaca

conda activate chewbbaca

chewBBACA.py ExtractCgMLST \
    -i ./allele_calls_all_samples/results_alleles.tsv \
    -o ./allele_calls_all_samples/cgmlst_matrix
```

```bash
# conda install -n chewbbaca -c bioconda grapetree
# Outside of the virtual machine, in your local machine, run
grapetree # "Load Data" > select cgMLST95.tsv > method MSTreeV2
```

![GrapeTree Visualization for ALL Shovill and Complete Genomes](./full_grapetree.png)

#### Useful `AlleleCall` options

| Option                                                                           | Function                                                                                     |
| -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| `-i`                                                                             | Input folder or text file containing genome paths.                                           |
| `-g`                                                                             | Schema folder.                                                                               |
| `-o`                                                                             | Output folder. If it already exists, chewBBACA may create a timestamped subfolder inside it. |
| `--cpu`                                                                          | Number of CPU cores.                                                                         |
| `--ptf`                                                                          | Prodigal training file; by default, the one stored in the schema is used if present.         |
| `--no-inferred`                                                                  | Report inferred alleles without adding them to the schema. Useful when the schema is shared. |
| `--gl`                                                                           | File listing loci to call, such as a locus list from `ExtractCgMLST`.                        |
| `--bsr`                                                                          | BLAST Score Ratio threshold; by default, the value stored in the schema is used.             |
| `--mode`                                                                         | Calling mode 1–4; mode 4 is the default and most complete mode.                              |
| `--cds-input`                                                                    | Treat input FASTA sequences as coding sequences and skip gene prediction.                    |
| `--output-novel`, `--output-missing`, `--output-unclassified`, `--output-masked` | Write additional output files.                                                               |
| `--hash-profiles`                                                                | Write profiles with hashed alleles, such as CRC32.                                           |

Use `chewBBACA.py AlleleCall -h` for the options supported by the installed version.

#### Protecting a shared schema

When new alleles are inferred, `AlleleCall` can add them to the schema. Avoid running multiple analyses concurrently against the same schema directory. Use one of these approaches when several users or jobs need to work independently:

- Run the samples together in one `AlleleCall` invocation, as in this practical.
- Give each user or analysis a separate copy of the starting schema.
- Use `--no-inferred` to report inferred alleles without modifying the schema.

### Output files and interpretation

#### Main output files

| File                                           | Contents                                                                                       |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| `results_alleles.tsv`                          | Main allelic profile table: one row per genome and one column per locus.                       |
| `results_statistics.tsv`                       | Number of loci in each classification for every genome.                                        |
| `results_contigsInfo.tsv`                      | Coordinates of each called locus (contig, start, stop and strand).                             |
| `cds_coordinates.tsv`                          | Coordinates of predicted coding sequences.                                                     |
| `loci_summary_stats.tsv`                       | Classification counts per locus.                                                               |
| `invalid_cds.txt`                              | Coding sequences discarded, for example because they are too short or contain ambiguous bases. |
| `paralogous_counts.tsv`, `paralogous_loci.tsv` | Loci matching CDSs similar to other loci.                                                      |
| `logging_info.txt`                             | Run summary and log information.                                                               |
| `novel_alleles.fasta`                          | Inferred novel allele sequences when `--output-novel` is requested.                            |

#### `results_alleles.tsv`

The first column identifies the genome; the remaining columns correspond to loci. Values are allele numbers or classifications:

| Genome | locus1 | locus2  | locus3 | locus4 | …   |
| ------ | ------ | ------- | ------ | ------ | --- |
| sample | 12     | `INF-3` | 1      | `LNF`  | …   |

#### Classifications

| Value            | Meaning                                                                                     |
| ---------------- | ------------------------------------------------------------------------------------------- |
| Number           | **EXC**: exact match (100% DNA identity) to a known allele.                                 |
| `INF-n`          | **INF**: inferred novel allele, similar to the locus but not identical to a known allele.   |
| `LNF`            | Locus not found.                                                                            |
| `PLOT3`, `PLOT5` | Possible locus at a contig tip; the gene may be cut at a contig boundary.                   |
| `LOTSC`          | Locus bigger than sequence contig.                                                          |
| `NIPH`, `NIPHEM` | Non-informative paralogous hit; multiple CDSs match the same locus.                         |
| `ASM`, `ALM`     | Allele smaller/larger than mode; size differs by more than 20% from the typical locus size. |
| `PAMA`           | Paralogous match; the CDS is similar to more than one locus.                                |

Only `EXC` and `INF` are valid allele calls. Other classes indicate loci that cannot be used reliably as ordinary allele calls.

#### `results_statistics.tsv` and `results_contigsInfo.tsv`

Check `results_statistics.tsv` for the number of loci in each class. In `results_contigsInfo.tsv`, locus positions are represented as `contig&start-stop&strand`, for example `contig2&162560-161414&-1`. Strand `1` is forward and `-1` is reverse. In a complete genome, the contig identifier can help determine whether a locus is on the chromosome or a plasmid.

#### Interpreting profiles

- A good, closed genome is expected to have most loci classified as `EXC` or `INF` and few or no `LNF` calls.
- Many special classes (`PLOT`, `LOTSC`, `NIPH`, `ASM`, `ALM`, `PAMA`) can indicate fragmentation, paralogy or contamination.
- Many `LNF` calls may indicate an unsuitable schema, incomplete genome or unsuitable training file.
- `INF-n` calls are new alleles for this schema; by default, chewBBACA adds inferred alleles unless `--no-inferred` is used.
- A profile alone does not establish relatedness. Compare multiple genomes and use a distance threshold suitable for the organism and schema.
- Missing and special-class loci are masked as `0` when calculating distances with `ExtractCgMLST`.

### Common problems

| Problem                                          | Cause or solution                                                                           |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| `chewBBACA.py: command not found`                | The environment is not active; run `conda activate chewbbaca`.                              |
| A single `.fna` is passed to `-i`                | `-i` expects a folder or a text file with genome paths.                                     |
| `DownloadSchema` does not download               | The destination may already exist and not be empty; choose an empty or new folder.          |
| Results appear in a `results_<TIMESTAMP>` folder | The output folder already existed; inspect the timestamped subfolder.                       |
| Many `LNF` loci                                  | Check the organism/schema match, genome quality and Prodigal training file.                 |
| Many `PLOT`, `NIPH`, `ASM` or `ALM` calls        | Check assembly fragmentation, paralogy and sample quality.                                  |
| Schema changes unexpectedly                      | Another run may have added inferred alleles. Use separate schema copies or `--no-inferred`. |
| Adapted schema has no training file              | Ridom schemas do not include one; provide a suitable `--ptf` if required.                   |

