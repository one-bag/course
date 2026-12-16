# ResFinder: antimicrobial resistance detection in *Enterococcus faecium*

Practical guide to comparing acquired resistance genes, chromosomal mutations and predicted phenotypes in a Shovill assembly and its corresponding complete genome.

---

## Contents

- [ResFinder: antimicrobial resistance detection in *Enterococcus faecium*](#resfinder-antimicrobial-resistance-detection-in-enterococcus-faecium)
  - [Contents](#contents)
  - [1. What does ResFinder do?](#1-what-does-resfinder-do)
    - [Before starting: identify the matching assemblies](#before-starting-identify-the-matching-assemblies)
  - [2. Activate and verify the preinstalled environment](#2-activate-and-verify-the-preinstalled-environment)
  - [3. Input files](#3-input-files)
  - [4. Run ResFinder on both assemblies](#4-run-resfinder-on-both-assemblies)
    - [4.1 Set up paths and database variables](#41-set-up-paths-and-database-variables)
    - [4.2 Run on the Shovill assembly](#42-run-on-the-shovill-assembly)
    - [4.3 Run on the complete genome](#43-run-on-the-complete-genome)
    - [4.4 Inspect and compare the results](#44-inspect-and-compare-the-results)
      - [Interpretation of ResFinder and PointFinder Results](#interpretation-of-resfinder-and-pointfinder-results)
        - [1. Predicted Resistance Phenotypes (`pheno_table_enterococcus_faecium.txt`)](#1-predicted-resistance-phenotypes-pheno_table_enterococcus_faeciumtxt)
        - [2. Acquired Resistance Genes (`ResFinder_results_tab.txt`)](#2-acquired-resistance-genes-resfinder_results_tabtxt)
        - [3. Chromosomal Point Mutations (`PointFinder_results.txt`)](#3-chromosomal-point-mutations-pointfinder_resultstxt)
      - [3. Chromosomal Point Mutations (`PointFinder_results.txt`)](#3-chromosomal-point-mutations-pointfinder_resultstxt-1)
    - [5. Inspect your own results](#5-inspect-your-own-results)
  - [6. Citation](#6-citation)
  - [More Information](#more-information)
    - [Installation on another machine and databases](#installation-on-another-machine-and-databases)
    - [Other input types and running on reads](#other-input-types-and-running-on-reads)
    - [Other options](#other-options)
    - [Expected output and key tables](#expected-output-and-key-tables)
      - [`ResFinder_results_tab.txt`](#resfinder_results_tabtxt)
      - [`pheno_table_enterococcus_faecium.txt`](#pheno_table_enterococcus_faeciumtxt)
      - [`PointFinder_results.txt`](#pointfinder_resultstxt)
    - [Interpreting the results](#interpreting-the-results)
    - [Common problems](#common-problems)
    - [Reproducibility](#reproducibility)

---

## 1. What does ResFinder do?

ResFinder identifies:

- **Acquired antimicrobial resistance genes**, by comparing the sequence with the ResFinder database.
- **Chromosomal point mutations** associated with resistance, using PointFinder databases for supported species.
- **Predicted phenotypes**, based on known associations between genes or mutations and antimicrobials.
- Optionally, **disinfectant resistance genes**, using the DisinFinder database.

ResFinder analyses genome assemblies with BLAST and raw reads with KMA. *Enterococcus faecium* has a PointFinder database and a species-specific phenotype panel.

**Limitations:** ResFinder reports genotypes and predictions, not measured susceptibility. A detected determinant does not guarantee resistance, and no detected hit does not guarantee susceptibility. The tool does not identify plasmids, but the `Contig` field can help locate a gene on a chromosome or plasmid in a closed genome. Database coverage and prediction accuracy vary by antimicrobial.

### Before starting: identify the matching assemblies

Use the course sheet to identify the Shovill assembly and complete genome that correspond to the same strain:

<a href="https://docs.google.com/spreadsheets/d/1g90DSIxnXKAhxLUkkhcUFDC1QgYH6moRIi0QYjiAXFE/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet</a>.

## 2. Activate and verify the preinstalled environment

The `resfinder` environment is already installed on the course machine. Activate it and verify the software and alignment tool versions:

```bash
conda activate resfinder

python -m resfinder -v
blastn -version | head -1
kma -v
```

Database paths and installation details are in [More Information](#installation-on-another-machine-and-databases).

## 3. Input files

Use the assembled nucleotide sequence for each sample: the Shovill `.fasta` and complete-genome `.fna`. Bakta annotations are not used.

| Input                                         | Option | Used in this practical?                                                                    |
| --------------------------------------------- | ------ | ------------------------------------------------------------------------------------------ |
| Assembled nucleotide FASTA (`.fasta`, `.fna`) | `-ifa` | Yes                                                                                        |
| FASTQ reads                                   | `-ifq` | No; see [Other input types and running on reads](#other-input-types-and-running-on-reads). |
| Bakta `.faa`, `.gff3` or `.gbff`              | —      | No                                                                                         |

Point mutations and the species-specific phenotype panel require the full species name: `-s "Enterococcus faecium"`.

## 4. Run ResFinder on both assemblies

The two runs use the same analysis options and default identity and coverage thresholds. Each has a separate output directory and temporary directory.

### 4.1 Set up paths and database variables

Replace `your-folder`, `your-shovill` and `your-complete` with the course user directory and matching assembly identifiers if you haven't change them at the top of the page.

```bash
SHOVILL_ID="your-shovill"
COMPLETE_ID="your-complete"

SHOVILL_GENOME="/home/biouser3/course/shared/data/p7/shovill_genomes/${SHOVILL_ID}_shovill.fasta"
COMPLETE_GENOME="/home/biouser3/course/shared/data/p7/complete_genomes/${COMPLETE_ID}/${COMPLETE_ID}.fna"

DB_ROOT="/home/biouser3/course/shared/data/p7/resfinder_db"
export CGE_RESFINDER_RESGENE_DB="$DB_ROOT/resfinder_db"
export CGE_RESFINDER_RESPOINT_DB="$DB_ROOT/pointfinder_db"
export CGE_DISINFINDER_DB="$DB_ROOT/disinfinder_db"

WORK_DIR="/home/biouser3/course/users/your-folder/work"
RESULTS_DIR="/home/biouser3/course/users/your-folder/results/resfinder"
TMP_BASE="/home/biouser3/course/users/your-folder/tmp/resfinder"

SHOVILL_OUT="$RESULTS_DIR/shovill_${SHOVILL_ID}"
COMPLETE_OUT="$RESULTS_DIR/complete_${COMPLETE_ID}"
SHOVILL_TMP="$TMP_BASE/shovill_${SHOVILL_ID}"
COMPLETE_TMP="$TMP_BASE/complete_${COMPLETE_ID}"

mkdir -p "$WORK_DIR" "$RESULTS_DIR" "$SHOVILL_TMP" "$COMPLETE_TMP"
ls -lh "$SHOVILL_GENOME" "$COMPLETE_GENOME"
```

The database directories and environment variables are described in [Installation on another machine and databases](#installation-on-another-machine-and-databases). The temporary paths are created under the course user's directory rather than the system temporary directory.

### 4.2 Run on the Shovill assembly

You won't see any output until the run is complete. The `TMPDIR`, `TMP` and `TEMP` variables are set to a writable temporary directory with enough space for intermediate files.

```bash
export TMPDIR="$SHOVILL_TMP"
export TMP="$SHOVILL_TMP"
export TEMP="$SHOVILL_TMP"

python -m resfinder \
  -ifa "$SHOVILL_GENOME" \
  -s "Enterococcus faecium" \
  --acquired \
  --point \
  --disinfectant \
  --unknown_mut \
  -o "$SHOVILL_OUT"
```

### 4.3 Run on the complete genome

Run this separately from the Shovill command so that a failure in one analysis does not prevent starting the other.

```bash
export TMPDIR="$COMPLETE_TMP"
export TMP="$COMPLETE_TMP"
export TEMP="$COMPLETE_TMP"

python -m resfinder \
  -ifa "$COMPLETE_GENOME" \
  -s "Enterococcus faecium" \
  --acquired \
  --point \
  --disinfectant \
  --unknown_mut \
  -o "$COMPLETE_OUT"
```

The runs request acquired genes, PointFinder mutations, disinfectant resistance genes and all mutations found in the supported PointFinder genes. They do not set custom identity or coverage thresholds.

### 4.4 Inspect and compare the results

The species-specific phenotype table, acquired-gene table and PointFinder report are useful starting points:

#### Interpretation of ResFinder and PointFinder Results

We will use the genome `GCF_058071585.1` and its shovill assembly as the reference for comparison.

##### 1. Predicted Resistance Phenotypes (`pheno_table_enterococcus_faecium.txt`)

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/shovill_contigs.fa/pheno_table_enterococcus_faecium.txt"
# You can also extract which antimicrobial is our assembly predicted to be resistant:
grep $'	Resistant	' "/home/biouser3/course/users/juse/results/resfinder/shovill_contigs.fa/pheno_table_enterococcus_faecium.txt" | cut -f1 | sort | paste -sd,
```

```text
# ResFinder phenotype results for enterococcus faecium.
# Sample: contigs.fa
# Antimicrobial              Class            WGS-predicted phenotype  Match  Genetic background
ampicillin                 beta-lactam      Resistant                3
chloramphenicol            amphenicol       No resistance            0
linezolid                  oxazolidinone    No resistance            0
gentamicin                 aminoglycoside   Resistant                2      aac(6')-Ii (aac(6')-Ii_L12710)
vancomycin                 glycopeptide     No resistance            0
fosfomycin                 fosfomycin       No resistance            0
teicoplanin                glycopeptide     No resistance            0
tigecycline                tetracycline     No resistance            0
erythromycin               macrolide        Resistant                3      msr(C) (msr(C)_AY004350), erm(B) (erm(B)_AF299292)
ciprofloxacin              quinolone        Resistant                3
quinupristin+dalfopristin  streptogramin a  No resistance            0
tetracycline               tetracycline     No resistance            0
```

```text
ampicillin,ciprofloxacin,erythromycin,gentamicin
```

```bash
# The same for the complete genome results.
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/complete_GCF_058071585.1/pheno_table_enterococcus_faecium.txt"
# You can also extract which antimicrobial is our assembly predicted to be resistant:
grep $'	Resistant	' "/home/biouser3/course/users/juse/results/resfinder/complete_GCF_058071585.1/pheno_table_enterococcus_faecium.txt" | cut -f1 | sort | paste -sd,
```

```text
# ResFinder phenotype results for enterococcus faecium.
# Sample: GCF_058071585.1.fna
# Antimicrobial              Class            WGS-predicted phenotype  Match  Genetic background
ampicillin                 beta-lactam      Resistant                3
quinupristin+dalfopristin  streptogramin a  No resistance            0
erythromycin               macrolide        Resistant                3      msr(C) (msr(C)_AY004350), erm(B) (erm(B)_AF299292)
linezolid                  oxazolidinone    No resistance            0
tigecycline                tetracycline     No resistance            0
ciprofloxacin              quinolone        Resistant                3
teicoplanin                glycopeptide     No resistance            0
chloramphenicol            amphenicol       No resistance            0
fosfomycin                 fosfomycin       No resistance            0
gentamicin                 aminoglycoside   Resistant                2      aac(6')-Ii (aac(6')-Ii_L12710)
tetracycline               tetracycline     Resistant                3      tet(M) (tet(M)_AM990992), tet(M) (tet(M)_FN433596)
vancomycin                 glycopeptide     No resistance            0
```

```text
ampicillin,ciprofloxacin,erythromycin,gentamicin,tetracycline
```

- **Multidrug-Resistant (MDR) Profile:** Both assemblies predict resistance to **ampicillin**, **gentamicin** (and high-level aminoglycoside resistance), **erythromycin**, and **ciprofloxacin**, while remaining susceptible (`No resistance`) to last-line agents such as **vancomycin**, **linezolid**, and **tigecycline**.
- **Key Difference — Tetracycline (`tet(M)`):** The closed genome (`GCF_058071585.1`) is predicted **Resistant** to tetracycline due to `tet(M)`, whereas the Shovill draft assembly reports **No resistance**. In short-read assemblies, `tet(M)` is frequently carried on multicopy conjugative transposons such as Tn*916*—often fragments across contig boundaries or collapses during assembly, falling below ResFinder's default coverage threshold.
- **Note on `Match` Codes & Missing Features:** `Match = 3` indicates a 100% identity and 100% length match, whereas `Match = 2` indicates full length with <100% sequence identity (`aac(6')-Ii` at 99.64% identity in the next results file: `ResFinder_results_tab.txt`). The `# WARNING: Missing features` block lists non-resistance polymorphisms in `gyrA` and `pbp5` that are present in PointFinder's variant catalog (`Unknown` phenotype) but have no clinical resistance rule assigned in the phenotype table.

---

##### 2. Acquired Resistance Genes (`ResFinder_results_tab.txt`)

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/shovill_contigs.fa/ResFinder_results_tab.txt"
```

```text
Resistance gene  Identity  Alignment Length/Gene Length  Coverage  Position in reference  Contig                                                                                                                         Position in contig  Phenotype                                                                                     Accession no.
aac(6')-Ii       99.64     549/549                       100.0     1..549                 contig00004 len=84492 cov=28.7 corr=0 origname=NODE_4_length_84492_cov_28.658714_pilon sw=shovill-spades/1.1.0 date=20261207   79633..80181        Tobramycin, Dibekacin, Gentamicin, Sisomicin, Netilmicin                                      L12710
ant(6)-Ia        100.00    909/909                       100.0     1..909                 contig00056 len=18214 cov=33.4 corr=0 origname=NODE_56_length_18214_cov_33.406066_pilon sw=shovill-spades/1.1.0 date=20261207  2564..3472          Streptomycin                                                                                  AF330699
aph(3')-III      100.00    795/795                       100.0     1..795                 contig00056 len=18214 cov=33.4 corr=0 origname=NODE_56_length_18214_cov_33.406066_pilon sw=shovill-spades/1.1.0 date=20261207  1138..1932          Kanamycin, Amikacin, Neomycin, Butirosin, Isepamicin, Lividomycin, Paromomycin, Ribostamycin  M26832
msr(C)           98.99     1479/1479                     100.0     1..1479                contig00030 len=35484 cov=29.3 corr=0 origname=NODE_30_length_35484_cov_29.303347_pilon sw=shovill-spades/1.1.0 date=20261207  27903..29381        Erythromycin, Telithromycin, Quinupristin, Pristinamycin IA, Virginiamycin S                  AY004350
erm(B)           100.00    738/738                       100.0     1..738                 contig00056 len=18214 cov=33.4 corr=0 origname=NODE_56_length_18214_cov_33.406066_pilon sw=shovill-spades/1.1.0 date=20261207  6731..7468          Erythromycin, Lincomycin, Clindamycin, Quinupristin, Pristinamycin IA, Virginiamycin S        AF299292
dfrG             100.00    498/498                       100.0     1..498                 contig00110 len=3434 cov=31.5 corr=0 origname=NODE_110_length_3434_cov_31.477794_pilon sw=shovill-spades/1.1.0 date=20261207   2584..3081          Trimethoprim                                                                                  AB205645
```

```bash
# The same for the complete genome results.
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/complete_GCF_058071585.1/ResFinder_results_tab.txt"
```

```text
Resistance gene  Identity  Alignment Length/Gene Length  Coverage  Position in reference  Contig                                                                                                     Position in contig  Phenotype                                                                                     Accession no.
aac(6')-Ii       99.64     549/549                       100.0     1..549                 NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               2297937..2298485    Tobramycin, Dibekacin, Gentamicin, Sisomicin, Netilmicin                                      L12710
ant(6)-Ia        100.00    909/909                       100.0     1..909                 NZ_JBYRGH010000002.1 Enterococcus faecium strain VREN1631 plasmid unnamed1, whole genome shotgun sequence  280851..281759      Streptomycin                                                                                  AF330699
aph(3')-III      100.00    795/795                       100.0     1..795                 NZ_JBYRGH010000002.1 Enterococcus faecium strain VREN1631 plasmid unnamed1, whole genome shotgun sequence  279425..280219      Kanamycin, Amikacin, Neomycin, Butirosin, Isepamicin, Lividomycin, Paromomycin, Ribostamycin  M26832
msr(C)           98.99     1479/1479                     100.0     1..1479                NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               2738551..2740029    Erythromycin, Telithromycin, Quinupristin, Pristinamycin IA, Virginiamycin S                  AY004350
erm(B)           100.00    738/738                       100.0     1..738                 NZ_JBYRGH010000002.1 Enterococcus faecium strain VREN1631 plasmid unnamed1, whole genome shotgun sequence  285018..285755      Erythromycin, Lincomycin, Clindamycin, Quinupristin, Pristinamycin IA, Virginiamycin S        AF299292
tet(M)           100.00    1920/1920                     100.0     1..1920                NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               1740045..1741964    Doxycycline, Tetracycline, Minocycline                                                        AM990992
tet(M)           100.0     1128/1920                     58.75     793..1920              NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               64219..65346        Doxycycline, Tetracycline, Minocycline                                                        FN433596
tet(M)           100.0     801/1920                      41.71875  1..801                 NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               60142..60942        Doxycycline, Tetracycline, Minocycline                                                        FN433596
dfrG             100.00    498/498                       100.0     1..498                 NZ_CM176512.1 Enterococcus faecium strain VREN1631 chromosome, whole genome shotgun sequence               63447..63944        Trimethoprim                                                                                  AB205645
```

- **Chromosomal vs. Plasmid Compartmentalization:**
  - **Chromosome (`NZ_CM176512.1`):** Carries the intrinsic *E. faecium* resistance genes `aac(6')-Ii` (aminoglycoside acetyltransferase, `contig00004`) and `msr(C)` (macrolide efflux, `contig00030`), along with acquired `dfrG` (trimethoprim resistance, `contig00110`) and two chromosomal copies of `tet(M)` (one intact copy at `1740045..1741964` and one copy interrupted by `dfrG` insertion at `60142..65346`).
  - **Plasmid (`plasmid unnamed1` / `contig00056`):** The three acquired resistance genes `aph(3')-III`, `ant(6)-Ia`, and `erm(B)` co-localize within a ~6.3 kb resistance cluster (`279425..285755` on `plasmid unnamed1`), which Shovill cleanly assembled into a single contig (`contig00056`, 18,214 bp), confirming plasmid-borne co-transfer of macrolide and aminoglycoside resistance.
- **Detection of Multiple `tet(M)` Copies in the Closed Genome:**
  - The closed genome reveals **two distinct chromosomal `tet(M)` loci**:
    1. **One intact copy (`AM990992`):** Full-length (`1920/1920 bp`, `100%` coverage and identity) at coordinates `1740045..1741964`, which confers functional tetracycline resistance.
    2. **One disrupted copy (`FN433596`):** Split into two non-overlapping partial hits (`1..801 bp` at `60142..60942` [41.72% coverage] and `793..1920 bp` at `64219..65346` [58.75% coverage]) caused by the insertion of the **`dfrG`** cassette (`63447..63944`) inside the `tet(M)` coding sequence.
  - Because `tet(M)` is duplicated on the chromosome, short-read assembly collapses the shared sequence and breaks the contigs, explaining why neither copy passes ResFinder's default 60% coverage filter in the Illumina assembly.

---

##### 3. Chromosomal Point Mutations (`PointFinder_results.txt`)

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/shovill_contigs.fa/PointFinder_results.txt"
```

```text
Mutation                  Nucleotide change  Amino acid change  Resistance                     PMID
gyrA p.S83Y               AGT -> TAT         S -> Y             Nalidixic Acid, Ciprofloxacin  -
gyrA p.N708D              AAT -> GAT         N -> D             Unknown                        -
parC p.S80R               AGC -> CGC         S -> R             Nalidixic Acid, Ciprofloxacin  12373497
pbp5 p.V24A               GTA -> GCA         V -> A             Ampicillin                     25182648
pbp5 p.T25A               ACT -> GCT         T -> A             Unknown                        -
pbp5 p.S27G               AGT -> GGT         S -> G             Ampicillin                     25182648
pbp5 p.R34Q               CGG -> CAG         R -> Q             Ampicillin                     25182648
pbp5 p.S39T               AGC -> ACC         S -> T             Unknown                        -
pbp5 p.G66E               GGA -> GAA         G -> E             Ampicillin                     25182648
pbp5 p.A68T               GCA -> ACA         A -> T             Ampicillin                     25182648
pbp5 p.E85D               GAA -> GAT         E -> D             Ampicillin                     25182648
pbp5 p.E100Q              GAG -> CAG         E -> Q             Ampicillin                     25182648
pbp5 p.K144Q              AAA -> CAA         K -> Q             Ampicillin                     25182648
pbp5 p.T172A              ACA -> GCA         T -> A             Ampicillin                     25182648
pbp5 p.L177I              TTA -> ATA         L -> I             Ampicillin                     25182648
pbp5 p.D204G              GAC -> GGC         D -> G             Ampicillin                     25182648
pbp5 p.A216S              GCA -> TCC         A -> S             Ampicillin                     25182648
pbp5 p.T324A              ACA -> GCA         T -> A             Ampicillin                     25182648
pbp5 p.Q408H              CAA -> CAT         Q -> H             Unknown                        -
pbp5 p.M426I              ATG -> ATA         M -> I             Unknown                        -
pbp5 p.Y460F              TAT -> TTT         Y -> F             Unknown                        -
pbp5 p.V462T              GTA -> ACA         V -> T             Unknown                        -
pbp5 p.V465_V465delinsVS  GT---T -> GTCAGT   V -> VS            Unknown                        -
pbp5 p.M485A              ATG -> GCG         M -> A             Ampicillin                     25182648
pbp5 p.N496K              AAT -> AAA         N -> K             Ampicillin                     25182648
pbp5 p.A499T              GCA -> ACA         A -> T             Ampicillin                     25182648
pbp5 p.E525D              GAG -> GAT         E -> D             Ampicillin                     25182648
pbp5 p.A558T              GCC -> ACC         A -> T             Unknown                        -
pbp5 p.G582S              GGC -> AGC         G -> S             Unknown                        -
pbp5 p.E629V              GAA -> GTA         E -> V             Ampicillin                     25182648
pbp5 p.K632Q              AAA -> CAA         K -> Q             Unknown                        -
pbp5 p.F638L              TTT -> CTT         F -> L             Unknown                        -
pbp5 p.P642L              CCT -> CTT         P -> L             Unknown                        -
pbp5 p.D644N              GAC -> AAC         D -> N             Unknown                        -
pbp5 p.P667S              CCC -> TCG         P -> S             Ampicillin                     25182648
```

```bash
# The same for the complete genome results.
column -t -s $'\t' "/home/biouser3/course/users/juse/results/resfinder/complete_GCF_058071585.1/PointFinder_results.txt"
```

```text
Mutation                  Nucleotide change  Amino acid change  Resistance                     PMID
gyrA p.S83Y               AGT -> TAT         S -> Y             Nalidixic Acid, Ciprofloxacin  -
gyrA p.N708D              AAT -> GAT         N -> D             Unknown                        -
parC p.S80R               AGC -> CGC         S -> R             Nalidixic Acid, Ciprofloxacin  12373497
pbp5 p.V24A               GTA -> GCA         V -> A             Ampicillin                     25182648
pbp5 p.T25A               ACT -> GCT         T -> A             Unknown                        -
pbp5 p.S27G               AGT -> GGT         S -> G             Ampicillin                     25182648
pbp5 p.R34Q               CGG -> CAG         R -> Q             Ampicillin                     25182648
pbp5 p.S39T               AGC -> ACC         S -> T             Unknown                        -
pbp5 p.G66E               GGA -> GAA         G -> E             Ampicillin                     25182648
pbp5 p.A68T               GCA -> ACA         A -> T             Ampicillin                     25182648
pbp5 p.E85D               GAA -> GAT         E -> D             Ampicillin                     25182648
pbp5 p.E100Q              GAG -> CAG         E -> Q             Ampicillin                     25182648
pbp5 p.K144Q              AAA -> CAA         K -> Q             Ampicillin                     25182648
pbp5 p.T172A              ACA -> GCA         T -> A             Ampicillin                     25182648
pbp5 p.L177I              TTA -> ATA         L -> I             Ampicillin                     25182648
pbp5 p.D204G              GAC -> GGC         D -> G             Ampicillin                     25182648
pbp5 p.A216S              GCA -> TCC         A -> S             Ampicillin                     25182648
pbp5 p.T324A              ACA -> GCA         T -> A             Ampicillin                     25182648
pbp5 p.Q408H              CAA -> CAT         Q -> H             Unknown                        -
pbp5 p.M426I              ATG -> ATA         M -> I             Unknown                        -
pbp5 p.Y460F              TAT -> TTT         Y -> F             Unknown                        -
pbp5 p.V462T              GTA -> ACA         V -> T             Unknown                        -
pbp5 p.V465_V465delinsVS  GT---T -> GTCAGT   V -> VS            Unknown                        -
pbp5 p.M485A              ATG -> GCG         M -> A             Ampicillin                     25182648
pbp5 p.N496K              AAT -> AAA         N -> K             Ampicillin                     25182648
pbp5 p.A499T              GCA -> ACA         A -> T             Ampicillin                     25182648
pbp5 p.E525D              GAG -> GAT         E -> D             Ampicillin                     25182648
pbp5 p.A558T              GCC -> ACC         A -> T             Unknown                        -
pbp5 p.G582S              GGC -> AGC         G -> S             Unknown                        -
pbp5 p.E629V              GAA -> GTA         E -> V             Ampicillin                     25182648
pbp5 p.K632Q              AAA -> CAA         K -> Q             Unknown                        -
pbp5 p.F638L              TTT -> CTT         F -> L             Unknown                        -
pbp5 p.P642L              CCT -> CTT         P -> L             Unknown                        -
pbp5 p.D644N              GAC -> AAC         D -> N             Unknown                        -
pbp5 p.P667S              CCC -> TCG         P -> S             Ampicillin                     25182648
```

- **100% Concordance Between Draft and Closed Genomes:** Both `shovill_contigs.fa` and `complete_GCF_058071585.1` detect the exact same **35 chromosomal point mutations**, demonstrating that short-read assembly accurately resolves core chromosomal housekeeping genes (`gyrA`, `parC`, and `pbp5`).
- **High-Level Fluoroquinolone Resistance (`gyrA` + `parC`):** The canonical double mutation **`gyrA` p.S83Y** (DNA gyrase subunit A) combined with **`parC` p.S80R** (topoisomerase IV subunit C) confers high-level resistance to ciprofloxacin, a hallmark of hospital-adapted clade A1 *E. faecium* (ST80).
- **High-Level Ampicillin Resistance (`pbp5`):** The low-affinity penicillin-binding protein gene **`pbp5`** harbors **19 resistance-associated amino acid substitutions** (including key C-terminal transpeptidase domain mutations such as **p.M485A**, **p.N496K**, **p.A499T**, **p.E629V**, and **p.P667S**), accounting for the predicted ampicillin resistance phenotype without requiring beta-lactamase production.

Compare which genes and mutations were detected, their identity and coverage, their contig locations, and the predicted phenotypes. See [Expected output and key tables](#expected-output-and-key-tables) and [Interpreting the results](#interpreting-the-results) for field definitions and interpretation notes.

## 5. Inspect your own results

```bash
# Use "q" lo exit `less` and return to the command prompt.
# If you prefer to print the full tables to the terminal, remove the `| less -S` at the end of each command.
column -t -s $'\t' "$SHOVILL_OUT/pheno_table_enterococcus_faecium.txt" | less -S
grep $'	Resistant	' "$SHOVILL_OUT/pheno_table_enterococcus_faecium.txt" | cut -f1 | sort | paste -sd,

column -t -s $'\t' "$COMPLETE_OUT/pheno_table_enterococcus_faecium.txt" | less -S
grep $'	Resistant	' "$COMPLETE_OUT/pheno_table_enterococcus_faecium.txt" | cut -f1 | sort | paste -sd,
```


```bash
column -t -s $'\t' "$SHOVILL_OUT/ResFinder_results_tab.txt" | less -S
column -t -s $'\t' "$COMPLETE_OUT/ResFinder_results_tab.txt" | less -S
```

```bash
column -t -s $'\t' "$SHOVILL_OUT/PointFinder_results.txt" | less -S
column -t -s $'\t' "$COMPLETE_OUT/PointFinder_results.txt" | less -S
```

## 6. Citation

When using ResFinder, cite:

> Bortolaia V, Kaas RS, Ruppe E, et al. *ResFinder 4.0 for predictions of phenotypes from genotypes.* J Antimicrob Chemother. 2020;75(12):3491–3500. doi:10.1093/jac/dkaa345

If using PointFinder, also cite:

> Zankari E, Allesøe R, Joensen KG, Cavaco LM, Lund O, Aarestrup FM. *PointFinder: a novel web tool for WGS-based detection of antimicrobial resistance associated with chromosomal point mutations in bacterial pathogens.* J Antimicrob Chemother. 2017;72(10):2764–2768. doi:10.1093/jac/dkx217

If using the alignment programs, cite BLAST+ and KMA:

> Camacho C, Coulouris G, Avagyan V, et al. *BLAST+: architecture and applications.* BMC Bioinformatics. 2009;10:421.

> Clausen PTLC, Aarestrup FM, Lund O. *Rapid and precise alignment of raw reads against redundant databases with KMA.* BMC Bioinformatics. 2018;19:307.

Repository: <https://github.com/genomicepidemiology/resfinder> · Web server: <https://cge.food.dtu.dk/services/ResFinder/>

## More Information

### Installation on another machine and databases

The course machine already has the `resfinder` environment and databases. The database root is:

```text
/home/biouser3/course/shared/data/p7/resfinder_db
```

It contains `resfinder_db` (acquired resistance genes and phenotype mappings), `pointfinder_db` (species-specific mutation data, including *E. faecium*) and `disinfinder_db` (disinfectant resistance genes). The variables exported in section 4 point to these directories. They need to be set in each new terminal; add them to `~/.bashrc` or `~/.zshrc` only if you want them to persist.

On a new Linux or macOS machine, install the application and alignment tools in a Conda environment:

```bash
conda create -y -c conda-forge -c bioconda \
  -n resfinder python=3.11 blast kma git pip
conda activate resfinder
python -m pip install resfinder
```

The database repositories can be cloned separately:

```bash
mkdir -p /path/to/databases
cd /path/to/databases

git clone https://bitbucket.org/genomicepidemiology/resfinder_db/
git clone https://bitbucket.org/genomicepidemiology/pointfinder_db/
git clone https://bitbucket.org/genomicepidemiology/disinfinder_db/
```

For read analysis, build the KMA indexes in each database:

```bash
for db in resfinder_db pointfinder_db disinfinder_db; do
  (cd "$db" && python3 INSTALL.py kma_index)
done
```

KMA indexing is needed for reads. Assembly analysis uses BLAST and does not require these indexes.

### Other input types and running on reads

ResFinder can analyse raw FASTQ reads directly with KMA; an assembly is not required for this mode. The database indexes must be available.

```bash
READS_TMP="/home/biouser3/course/users/your-folder/tmp/resfinder/reads_sample"
mkdir -p "$READS_TMP"
export TMPDIR="$READS_TMP"
export TMP="$READS_TMP"
export TEMP="$READS_TMP"

python -m resfinder \
  -ifq reads_R1.fastq.gz reads_R2.fastq.gz \
  -s "Enterococcus faecium" \
  --acquired \
  --point \
  -o results/resfinder_reads
```

One file after `-ifq` is treated as single-end reads; two files are paired-end. Add `--nanopore` for Oxford Nanopore reads. Results from reads and assemblies can differ in coverage and copy-number representation.

### Other options

| Option                                    | Function                                                                                            |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------- |
| `-ifa`                                    | Input assembly in FASTA format.                                                                     |
| `-ifq`                                    | Input FASTQ reads: one file for single-end or two for paired-end.                                   |
| `--nanopore`                              | Indicates Oxford Nanopore reads.                                                                    |
| `-o`, `--outputPath`                      | Output directory.                                                                                   |
| `-s`, `--species`                         | Species name; required for PointFinder and the species-specific phenotype panel.                    |
| `--acquired` (`-acq`)                     | Search for acquired resistance genes.                                                               |
| `--point` (`-c`)                          | Search for chromosomal point mutations.                                                             |
| `--disinfectant` (`-d`)                   | Search for disinfectant resistance genes.                                                           |
| `--unknown_mut` (`-u`)                    | Report mutations found in PointFinder genes even if they are not known to cause resistance.         |
| `-l`, `--min_cov`                         | Minimum acquired-gene coverage (0–1); default 0.60.                                                 |
| `-t`, `--threshold`                       | Minimum acquired-gene identity (0–1); default 0.80.                                                 |
| `-l_p`, `-t_p`                            | Coverage and identity thresholds for point mutations; default to the corresponding gene thresholds. |
| `-g`, `--specific_gene`                   | Search only for specified genes.                                                                    |
| `-ao`, `--acq_overlap`                    | Allowed overlap between acquired genes; default 30 nucleotides.                                     |
| `--ignore_indels`, `--ignore_stop_codons` | Ignore frameshift indels or premature stop codons in PointFinder.                                   |
| `--ignore_missing_species`                | Continue if a species has no PointFinder database; point mutations are then skipped.                |
| `-db_res`, `-db_point`, `-db_disinf`      | Specify database paths instead of using environment variables.                                      |
| `-b`, `-k`                                | Specify paths to `blastn` and `kma`.                                                                |
| `-j`                                      | Specify the JSON output file name and path.                                                         |
| `-v`                                      | Show the ResFinder version.                                                                         |

The default acquired-gene thresholds are 60% coverage and 80% identity. Do not change them for this comparison. Check `python -m resfinder -h` for the installed version's full options.

### Expected output and key tables

The output directory contains files including:

| File                                   | Contents                                                                                           |
| -------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `pheno_table_enterococcus_faecium.txt` | Predicted phenotypes for the species-specific panel; primary phenotype summary for this practical. |
| `pheno_table.txt`                      | Predictions for all antimicrobials in the database; interpret with caution.                        |
| `ResFinder_results_tab.txt`            | Acquired resistance genes in tab-separated format.                                                 |
| `ResFinder_results_table.txt`          | Acquired genes grouped by antimicrobial class.                                                     |
| `ResFinder_results.txt`                | Acquired genes by class, with reference alignments.                                                |
| `ResFinder_Hit_in_genome_seq.fsa`      | Matching sequences from the input genome.                                                          |
| `ResFinder_Resistance_gene_seq.fsa`    | Matching reference sequences from the database.                                                    |
| `PointFinder_results.txt`              | Detected point mutations and associated resistance.                                                |
| `PointFinder_table.txt`                | Genes scanned for point mutations and their mutations.                                             |
| `PointFinder_prediction.txt`           | Prediction per antimicrobial class.                                                                |
| `<input_filename>.json`                | Results in JSON format.                                                                            |

#### `ResFinder_results_tab.txt`

One row per acquired gene hit:

| Column                         | Meaning                                                                                      |
| ------------------------------ | -------------------------------------------------------------------------------------------- |
| `Resistance gene`              | Detected gene and allele.                                                                    |
| `Identity`                     | Percentage identity to the reference gene.                                                   |
| `Alignment Length/Gene Length` | Aligned length divided by reference-gene length.                                             |
| `Coverage`                     | Percentage of the reference gene covered.                                                    |
| `Position in reference`        | Aligned positions in the reference gene.                                                     |
| `Contig`                       | Sequence record containing the hit; may identify chromosome or plasmid in a complete genome. |
| `Position in contig`           | Coordinates of the hit in the sequence record.                                               |
| `Phenotype`                    | Antimicrobials linked to the gene.                                                           |
| `Accession no.`                | Reference gene accession.                                                                    |

#### `pheno_table_enterococcus_faecium.txt`

One row per antimicrobial in the species-specific panel:

| Column                    | Meaning                                                                                    |
| ------------------------- | ------------------------------------------------------------------------------------------ |
| `Antimicrobial`           | Antimicrobial compound.                                                                    |
| `Class`                   | Antimicrobial class.                                                                       |
| `WGS-predicted phenotype` | Genotype-based prediction.                                                                 |
| `Match`                   | Comparison with a measured phenotype; not applicable unless a measured result is provided. |
| `Genetic background`      | Genes and/or mutations supporting the prediction.                                          |

#### `PointFinder_results.txt`

One row per mutation found:

| Column              | Meaning                                  |
| ------------------- | ---------------------------------------- |
| `Mutation`          | Gene and mutation.                       |
| `Nucleotide change` | Change at DNA level.                     |
| `Amino acid change` | Change at protein level.                 |
| `Resistance`        | Antimicrobials affected by the mutation. |
| `PMID`              | Publication supporting the association.  |

### Interpreting the results

- Start with `pheno_table_enterococcus_faecium.txt`; `pheno_table.txt` contains a broader set of predictions and should be interpreted cautiously.
- Review `Genetic background` to see which genes or mutations support each predicted phenotype.
- Hits with identity and coverage near 100% are generally stronger than hits close to the default thresholds (80% identity and 60% coverage).
- Use `Contig` to locate acquired genes in the closed genome. A contig name alone does not establish whether an element is mobile.
- Point mutations are reported only when `--point` is used with a supported species.
- A predicted phenotype is not a measured susceptibility result. No hit means that no known determinant was detected, not that the isolate is susceptible.
- Compare Shovill and complete-genome runs for concordant calls and differences in identity, coverage, contig location and phenotype evidence.

To inspect key files in a terminal:

```bash
column -t -s $'\t' "$SHOVILL_OUT/ResFinder_results_tab.txt" | less -S
column -t -s $'\t' "$COMPLETE_OUT/ResFinder_results_tab.txt" | less -S

column -t -s $'\t' "$SHOVILL_OUT/PointFinder_results.txt" | less -S
column -t -s $'\t' "$COMPLETE_OUT/PointFinder_results.txt" | less -S
```

### Common problems

| Problem                                            | Cause or solution                                                                                                                   |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `Could not locate ResFinder database path`         | The database environment variables are not set in this terminal. Re-run the exports in section 4 or pass database paths explicitly. |
| `blastn` or `kma` not found                        | Activate the `resfinder` environment and check the installation.                                                                    |
| Error about species or no point mutations          | Use the full species name in quotes and confirm that PointFinder supports it.                                                       |
| No `pheno_table_enterococcus_faecium.txt`          | The species was not provided or no species-specific panel is available.                                                             |
| No point mutations reported                        | Check `--point`, species selection and the PointFinder database.                                                                    |
| Read analysis fails                                | Ensure the databases have KMA indexes.                                                                                              |
| Temporary-file or disk-space errors                | Check that `TMPDIR`, `TMP` and `TEMP` point to an existing writable directory with enough space.                                    |
| Output directory already contains previous results | Use a new output directory for each run.                                                                                            |
| Database clone fails                               | Check network access or proxy settings; the course machine already has the databases.                                               |

### Reproducibility

Record the ResFinder version (`python -m resfinder -v`) and the database versions (repository commit or date). The database-version commands can be run with:

```bash
for db in "$CGE_RESFINDER_RESGENE_DB" "$CGE_RESFINDER_RESPOINT_DB" "$CGE_DISINFINDER_DB"; do
  git -C "$db" log -1 --format="%H %cd"
done
```
