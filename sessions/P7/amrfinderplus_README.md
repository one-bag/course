# AMRFinderPlus: antimicrobial resistance detection in *Enterococcus faecium*

Practical guide to comparing resistance genes and point mutations in a Shovill assembly and its corresponding complete genome.

---

## Contents

- [AMRFinderPlus: antimicrobial resistance detection in *Enterococcus faecium*](#amrfinderplus-antimicrobial-resistance-detection-in-enterococcus-faecium)
  - [Contents](#contents)
  - [1. What does AMRFinderPlus do?](#1-what-does-amrfinderplus-do)
    - [Before starting: identify the matching assemblies](#before-starting-identify-the-matching-assemblies)
    - [AMRFinderPlus vs. ResFinder](#amrfinderplus-vs-resfinder)
  - [2. Activate and verify the preinstalled environment](#2-activate-and-verify-the-preinstalled-environment)
    - [Input files](#input-files)
  - [4. Run AMRFinderPlus on both assemblies](#4-run-amrfinderplus-on-both-assemblies)
    - [4.1 Set up the paths](#41-set-up-the-paths)
    - [4.2 Run on the Shovill assembly](#42-run-on-the-shovill-assembly)
    - [4.3 Run on the complete genome](#43-run-on-the-complete-genome)
  - [5. Compare the reference results and complete the exercise](#5-compare-the-reference-results-and-complete-the-exercise)
    - [5.1 Guided comparison: the course reference genome](#51-guided-comparison-the-course-reference-genome)
      - [Summary \& Interpretation of AMRFinderPlus Results](#summary--interpretation-of-amrfinderplus-results)
    - [5.2 Exercise: compare your assigned genomes](#52-exercise-compare-your-assigned-genomes)
  - [6. Citation](#6-citation)
  - [More Information](#more-information)
    - [Installation and database](#installation-and-database)
    - [Input modes and Bakta files](#input-modes-and-bakta-files)
    - [Compare the two assemblies](#compare-the-two-assemblies)
    - [Example using short reads](#example-using-short-reads)
    - [Useful options](#useful-options)
    - [Expected output](#expected-output)
      - [`Method` values](#method-values)
    - [Common problems](#common-problems)

---

## 1. What does AMRFinderPlus do?

AMRFinderPlus, developed by NCBI, identifies antimicrobial resistance genes and resistance-associated point mutations in assembled protein and/or nucleotide sequences. The `--plus` option can also search for stress-resistance genes and virulence factors in supported organisms.

It compares the input against the NCBI reference database using BLAST and HMMER, and uses a hierarchical gene-family tree to classify hits.

**Limitations:** AMRFinderPlus does not identify plasmids or predict clinical susceptibility. In a closed genome, `Contig id` can show which molecule contains a hit. A detected gene does not guarantee resistance, and no detected hit does not establish susceptibility.

### Before starting: identify the matching assemblies

Use the course sheet to identify the Shovill assembly and complete genome that correspond to the same strain:

<a href="https://docs.google.com/spreadsheets/d/1g90DSIxnXKAhxLUkkhcUFDC1QgYH6moRIi0QYjiAXFE/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet</a>.

### AMRFinderPlus vs. ResFinder

|                                          | AMRFinderPlus                                                                 | ResFinder (with PointFinder)                                                                                               |
| ---------------------------------------- | ----------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- |
| Main question                            | Which AMR genes and known resistance-associated mutations are present?        | Which acquired AMR genes and chromosomal resistance mutations are present, and what resistance phenotype can be predicted? |
| Detects acquired AMR genes               | Yes                                                                           | Yes                                                                                                                        |
| Detects chromosomal resistance mutations | Yes, for selected bacterial taxa                                              | Yes, through PointFinder, for supported bacterial taxa                                                                     |
| Reference database curation              | NCBI-curated Reference Gene Catalog and Reference HMM Catalog                 | Expert-reviewed ResFinder and PointFinder databases                                                                        |
| Curation strategy                        | Highly curated AMR-specific `Core` database, with an additional `Plus` subset | Expert-reviewed resistance determinants and literature-supported genotype-to-phenotype associations                        |
| Search methods                           | BLAST-based searches and HMMER                                                | Sequence similarity-based searches                                                                                         |
| Uses Hidden Markov Models (HMMs)         | Yes                                                                           | No, not as its primary detection strategy                                                                                  |
| Detects additional gene categories       | Yes, including selected virulence, biocide and stress resistance genes        | Primarily focused on antimicrobial resistance determinants                                                                 |
| Genotype-to-phenotype prediction         | No                                                                            | Yes, in ResFinder 4.0                                                                                                      |
| Species-specific in silico antibiograms  | No standard functionality                                                     | Yes, for supported species and antimicrobial panels                                                                        |
| Classifies resistance determinants       | Yes, using a hierarchical classification system                               | Yes, associating genes and mutations with antimicrobial classes and compounds                                              |

## 2. Activate and verify the preinstalled environment

The `amrfinder` environment is already installed on the course machine. Activate it and check the software and database versions:

```bash
conda activate amrfinder

# Set the database path for the practical. The `latest` symlink points to the prepared database release.
export AMRFINDER_DB=/home/biouser3/course/shared/data/p7/amrfinderplus_db/latest

amrfinder -V
amrfinder -l | grep -i enterococcus
```

`amrfinder -V` reports the AMRFinderPlus software and database versions. The database path used for the practical is set in section 4 and described in [More Information](#installation-and-database).

### Input files

The main practical uses only nucleotide assemblies (`.fasta` from Shovill and `.fna` from the complete genome), so both are analysed in nucleotide mode with the same parameters.

| File             | Option | Used in the main practical?                                                         |
| ---------------- | ------ | ----------------------------------------------------------------------------------- |
| `.fna`, `.fasta` | `-n`   | Yes                                                                                 |
| `.faa`           | `-p`   | No; see [Input modes and Bakta files](#input-modes-and-bakta-files).                |
| `.gff3`          | `-g`   | No; used with protein input in the combined mode.                                   |
| `.gbff`          | —      | Not used in the main workflow.                                                      |
| FASTQ reads      | —      | Not accepted directly; see [Example using short reads](#example-using-short-reads). |

Use `-O Enterococcus_faecium` to enable curated point-mutation screening for *E. faecium*.

## 4. Run AMRFinderPlus on both assemblies

The runs use nucleotide input only, the same organism, and AMRFinderPlus's default search thresholds.

### 4.1 Set up the paths

Replace `your-folder`, `your-shovill` and `your-complete` with the course user directory and matching assembly identifiers. The `.fna` extension is used for the complete-genome sequence; `.fan` would be a typo.

```bash
SHOVILL_ID="your-shovill"
COMPLETE_ID="your-complete"

SHOVILL_GENOME="/home/biouser3/course/shared/data/p7/shovill_genomes/${SHOVILL_ID}_shovill.fasta"
COMPLETE_GENOME="/home/biouser3/course/shared/data/p7/complete_genomes/${COMPLETE_ID}/${COMPLETE_ID}.fna"

AMRFINDER_DB="/home/biouser3/course/shared/data/p7/amrfinderplus_db/latest"
RESULTS_DIR="/home/biouser3/course/users/your-folder/results/amrfinderplus"
mkdir -p "$RESULTS_DIR"

ls -lh "$SHOVILL_GENOME" "$COMPLETE_GENOME"
```

The `latest` symlink points to the prepared database release. Database setup details are in [Installation and database](#installation-and-database).

### 4.2 Run on the Shovill assembly

```bash
amrfinder \
  --nucleotide "$SHOVILL_GENOME" \
  --database "$AMRFINDER_DB" \
  --organism Enterococcus_faecium \
  --name "$SHOVILL_ID" \
  --output "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv"
```

### 4.3 Run on the complete genome

Run this separately from the Shovill command so that a failure in one analysis does not prevent starting the other.

```bash
amrfinder \
  --nucleotide "$COMPLETE_GENOME" \
  --database "$AMRFINDER_DB" \
  --organism Enterococcus_faecium \
  --name "$COMPLETE_ID" \
  --output "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv"
```

These are equivalent nucleotide-only analyses. They do not use Bakta protein or annotation files, `--plus`, or custom identity/coverage thresholds. See [Input modes and Bakta files](#input-modes-and-bakta-files) for the combined alternative.

## 5. Compare the reference results and complete the exercise

### 5.1 Guided comparison: the course reference genome

First, work through the reference pair used in the other practicals: the complete genome `GCF_058071585.1` and its matching Shovill assembly.

```bash
column -t -s $'\t' "/home/biouser3/course/users/juse/results/amrfinderplus/shovill_contigs.fa.tsv"
```

```text
Name        Protein id  Contig id    Start  Stop   Strand  Element symbol  Element name                                            Scope  Type  Subtype  Class                                Subclass                                           Method  Target length  Reference sequence length  % Coverage of reference  % Identity to reference  Alignment length  Closest reference accession  Closest reference name                                  HMM accession  HMM description
contigs.fa  NA          contig00004  79633  80178  +       aac(6')-I       aminoglycoside 6'-N-acetyltransferase                   core   AMR   AMR      AMINOGLYCOSIDE                       AMINOGLYCOSIDE                                     EXACTX  182            182                        100.00                   100.00                   182               WP_002289795.1               aminoglycoside 6'-N-acetyltransferase                   NA             NA
contigs.fa  NA          contig00008  35582  38050  -       gyrA_S83Y       Enterococcus faecium quinolone resistant GyrA           core   AMR   POINT    QUINOLONE                            QUINOLONE                                          POINTX  823            823                        100.00                   99.64                    823               WP_137277832.1               DNA gyrase subunit A GyrA                               NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_A499T      Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_E629V      Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_M426I      Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_M485A      Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_N496K      Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00017  871    2907   +       pbp5_S466SS     Enterococcus faecium beta-lactam resistant Pbp5         core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX  679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                            NA             NA
contigs.fa  NA          contig00018  27897  30344  +       parC_S80R       Enterococcus faecium quinolone resistant ParC           core   AMR   POINT    QUINOLONE                            QUINOLONE                                          POINTX  816            816                        100.00                   99.75                    816               WP_115256011.1               DNA topoisomerase IV subunit A ParC                     NA             NA
contigs.fa  NA          contig00030  27903  29378  +       msr(C)          ABC-F type ribosomal protection protein Msr(C)          core   AMR   AMR      MACROLIDE/STREPTOGRAMIN              AZITHROMYCIN/ERYTHROMYCIN/STREPTOGRAMIN B/TYLOSIN  BLASTX  492            492                        100.00                   98.98                    492               WP_063854349.1               ABC-F type ribosomal protection protein Msr(C)          NA             NA
contigs.fa  NA          contig00056  1141   1932   -       aph(3')-IIIa    aminoglycoside O-phosphotransferase APH(3')-IIIa        core   AMR   AMR      AMINOGLYCOSIDE                       AMIKACIN/KANAMYCIN                                 EXACTX  264            264                        100.00                   100.00                   264               WP_001096887.1               aminoglycoside O-phosphotransferase APH(3')-IIIa        NA             NA
contigs.fa  NA          contig00056  2028   2567   -       sat4            streptothricin N-acetyltransferase Sat4                 core   AMR   AMR      STREPTOTHRICIN                       STREPTOTHRICIN                                     EXACTX  180            180                        100.00                   100.00                   180               WP_000627290.1               streptothricin N-acetyltransferase Sat4                 NA             NA
contigs.fa  NA          contig00056  2567   3472   -       ant(6)-Ia       aminoglycoside nucleotidyltransferase ANT(6)-Ia         core   AMR   AMR      AMINOGLYCOSIDE                       STREPTOMYCIN                                       EXACTX  302            302                        100.00                   100.00                   302               WP_001255866.1               aminoglycoside nucleotidyltransferase ANT(6)-Ia         NA             NA
contigs.fa  NA          contig00056  6734   7468   -       erm(B)          23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B)  core   AMR   AMR      LINCOSAMIDE/MACROLIDE/STREPTOGRAMIN  CLINDAMYCIN/ERYTHROMYCIN/STREPTOGRAMIN B           EXACTX  245            245                        100.00                   100.00                   245               WP_001038792.1               23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B)  NA             NA
contigs.fa  NA          contig00110  2587   3081   -       dfrG            trimethoprim-resistant dihydrofolate reductase DfrG     core   AMR   AMR      TRIMETHOPRIM                         TRIMETHOPRIM                                       EXACTX  165            165                        100.00                   100.00                   165               WP_000868795.1               trimethoprim-resistant dihydrofolate reductase DfrG     NA             NA
```

```bash
# The same for the complete genome results.
column -t -s $'\t' "/home/biouser3/course/users/juse/results/amrfinderplus/complete_GCF_058071585.1.tsv"
```

```text
Name             Protein id  Contig id             Start    Stop     Strand  Element symbol  Element name                                                 Scope  Type  Subtype  Class                                Subclass                                           Method    Target length  Reference sequence length  % Coverage of reference  % Identity to reference  Alignment length  Closest reference accession  Closest reference name                                       HMM accession  HMM description
GCF_058071585.1  NA          NZ_CM176512.1         6208     8676     +       gyrA_S83Y       Enterococcus faecium quinolone resistant GyrA                core   AMR   POINT    QUINOLONE                            QUINOLONE                                          POINTX    823            823                        100.00                   99.64                    823               WP_137277832.1               DNA gyrase subunit A GyrA                                    NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         63450    63944    -       dfrG            trimethoprim-resistant dihydrofolate reductase DfrG          core   AMR   AMR      TRIMETHOPRIM                         TRIMETHOPRIM                                       EXACTX    165            165                        100.00                   100.00                   165               WP_000868795.1               trimethoprim-resistant dihydrofolate reductase DfrG          NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         64219    65343    +       tet(M)          tetracycline resistance ribosomal protection protein Tet(M)  core   AMR   AMR      TETRACYCLINE                         TETRACYCLINE                                       PARTIALX  375            639                        58.69                    100.00                   375               WP_000691737.1               tetracycline resistance ribosomal protection protein Tet(M)  NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1203383  1205830  +       parC_S80R       Enterococcus faecium quinolone resistant ParC                core   AMR   POINT    QUINOLONE                            QUINOLONE                                          POINTX    816            816                        100.00                   99.75                    816               WP_115256011.1               DNA topoisomerase IV subunit A ParC                          NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_A499T      Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_E629V      Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_M426I      Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_M485A      Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_N496K      Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1523280  1525316  -       pbp5_S466SS     Enterococcus faecium beta-lactam resistant Pbp5              core   AMR   POINT    BETA-LACTAM                          BETA-LACTAM                                        POINTX    679            678                        100.00                   95.88                    679               WP_070676928.1               penicillin-binding protein 5                                 NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         1740045  1741961  +       tet(M)          tetracycline resistance ribosomal protection protein Tet(M)  core   AMR   AMR      TETRACYCLINE                         TETRACYCLINE                                       EXACTX    639            639                        100.00                   100.00                   639               WP_000691736.1               tetracycline resistance ribosomal protection protein Tet(M)  NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         2297940  2298485  -       aac(6')-I       aminoglycoside 6'-N-acetyltransferase                        core   AMR   AMR      AMINOGLYCOSIDE                       AMINOGLYCOSIDE                                     EXACTX    182            182                        100.00                   100.00                   182               WP_002289795.1               aminoglycoside 6'-N-acetyltransferase                        NA             NA
GCF_058071585.1  NA          NZ_CM176512.1         2738554  2740029  -       msr(C)          ABC-F type ribosomal protection protein Msr(C)               core   AMR   AMR      MACROLIDE/STREPTOGRAMIN              AZITHROMYCIN/ERYTHROMYCIN/STREPTOGRAMIN B/TYLOSIN  BLASTX    492            492                        100.00                   98.98                    492               WP_063854349.1               ABC-F type ribosomal protection protein Msr(C)               NA             NA
GCF_058071585.1  NA          NZ_JBYRGH010000002.1  279428   280219   -       aph(3')-IIIa    aminoglycoside O-phosphotransferase APH(3')-IIIa             core   AMR   AMR      AMINOGLYCOSIDE                       AMIKACIN/KANAMYCIN                                 EXACTX    264            264                        100.00                   100.00                   264               WP_001096887.1               aminoglycoside O-phosphotransferase APH(3')-IIIa             NA             NA
GCF_058071585.1  NA          NZ_JBYRGH010000002.1  280315   280854   -       sat4            streptothricin N-acetyltransferase Sat4                      core   AMR   AMR      STREPTOTHRICIN                       STREPTOTHRICIN                                     EXACTX    180            180                        100.00                   100.00                   180               WP_000627290.1               streptothricin N-acetyltransferase Sat4                      NA             NA
GCF_058071585.1  NA          NZ_JBYRGH010000002.1  280854   281759   -       ant(6)-Ia       aminoglycoside nucleotidyltransferase ANT(6)-Ia              core   AMR   AMR      AMINOGLYCOSIDE                       STREPTOMYCIN                                       EXACTX    302            302                        100.00                   100.00                   302               WP_001255866.1               aminoglycoside nucleotidyltransferase ANT(6)-Ia              NA             NA
GCF_058071585.1  NA          NZ_JBYRGH010000002.1  285021   285755   -       erm(B)          23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B)       core   AMR   AMR      LINCOSAMIDE/MACROLIDE/STREPTOGRAMIN  CLINDAMYCIN/ERYTHROMYCIN/STREPTOGRAMIN B           EXACTX    245            245                        100.00                   100.00                   245               WP_001038792.1               23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B)       NA             NA
```

You can use the following command to obtain all the values in the column `Element symbol`:

```bash
tail -n +2 "/home/biouser3/course/users/juse/results/amrfinderplus/shovill_contigs.fa.tsv" | cut -f7 | paste -sd,
```

```text
aac(6')-I,gyrA_S83Y,pbp5_A499T,pbp5_E629V,pbp5_M426I,pbp5_M485A,pbp5_N496K,pbp5_S466SS,parC_S80R,msr(C),aph(3')-IIIa,sat4,ant(6)-Ia,erm(B),dfrG
```

```bash
tail -n +2 "/home/biouser3/course/users/juse/results/amrfinderplus/complete_GCF_058071585.1.tsv" | cut -f7 | paste -sd,
```

```text
gyrA_S83Y,dfrG,tet(M),parC_S80R,pbp5_A499T,pbp5_E629V,pbp5_M426I,pbp5_M485A,pbp5_N496K,pbp5_S466SS,tet(M),aac(6')-I,msr(C),aph(3')-IIIa,sat4,ant(6)-Ia,erm(B)
```

#### Summary & Interpretation of AMRFinderPlus Results

- **Unified Output (`AMR` + `POINT` in a Single Table):** Unlike ResFinder and PointFinder, which split acquired genes and point mutations into separate outputs, AMRFinderPlus combines both in a single table (`Subtype = AMR` vs. `Subtype = POINT`), evaluating translated nucleotide sequences (`Method = EXACTX`, `BLASTX`, `POINTX`, and `PARTIALX`) against NCBI's Reference Gene Catalog.
- **Additional Resistance Determinant Detected (`sat4`):** AMRFinderPlus identifies **`sat4`** (streptothricin *N*-acetyltransferase, `100%` identity and coverage) located directly between `aph(3')-IIIa` and `ant(6)-Ia` on `contig00056` (`2028..2567`) / `plasmid unnamed1` (`280315..280854`). Together, `aph(3')-IIIa`–`sat4`–`ant(6)-Ia` form the classic enterococcal **Tn*5405*-like resistance gene cluster** (often linked to `erm(B)`), which ResFinder missed because streptothricin is outside its default antimicrobial panel (at day 2026/12/15).
- **Confirmation of the `tet(M)` Assembly Artifact:**
  - In the closed genome (`GCF_058071585.1`), AMRFinderPlus detects one intact chromosomal copy of **`tet(M)`** (`EXACTX`, `639/639 aa`, `100%` identity at `1740045..1741961`) and a second truncated copy (`PARTIALX`, `375/639 aa`, `58.69%` coverage at `64219..65343`) immediately downstream of `dfrG` (`63450..63944`), confirming that `dfrG` integration interrupted the second `tet(M)` locus.
  - Neither `tet(M)` hit appears in `shovill_contigs.fa.tsv`, confirming that short-read assembly collapsed/fragmented the duplicated `tet(M)` region below detection thresholds.
- **Curated Clinical Point Mutations (`POINTX`):** Instead of listing all 35 polymorphic positions in `gyrA`, `parC`, and `pbp5` (including neutral/unvalidated variants), AMRFinderPlus filters for **8 clinically validated resistance mutations**: **`gyrA_S83Y`** and **`parC_S80R`** (fluoroquinolone resistance), plus six key **`pbp5`** alterations (**`pbp5_M426I`**, **`pbp5_S466SS`**, **`pbp5_M485A`**, **`pbp5_N496K`**, **`pbp5_A499T`**, and **`pbp5_E629V`**) driving beta-lactam/ampicillin resistance.
- **Consistent Compartmentalization:** Both tools, RESFinder and AMRFinderPlus, agree on the genomic architecture: intrinsic/chromosomal determinants (`aac(6')-I`, `msr(C)`, `gyrA`, `parC`, `pbp5`, `dfrG`, and `tet(M)`) reside on the chromosome (`NZ_CM176512.1`), while the acquired `aph(3')-IIIa`-`sat4`-`ant(6)-Ia`-`erm(B)` multidrug-resistance cluster is carried on `plasmid unnamed1` (`NZ_JBYRGH010000002.1` / `contig00056`).

### 5.2 Exercise: compare your assigned genomes

Now replace the reference paths and identifiers in section 4.1 with the Shovill assembly and complete genome assigned to you. Run both analyses using the same nucleotide-only commands and default thresholds, then inspect the resulting TSV files:

```bash
column -t -s $'\t' "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv"
column -t -s $'\t' "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv"
```

Summarize the shared and differing genes or mutations, their `Method`, coverage and identity, and their contig locations. Distinguish an assembly-related partial hit from evidence of a true biological difference; AMRFinderPlus results alone do not establish clinical susceptibility.

You can use the following command to obtain all the values in the column `Element symbol`:

```bash
tail -n +2 "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv" | cut -f7 | paste -sd,
tail -n +2 "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv" | cut -f7 | paste -sd,
```

## 6. Citation

When using AMRFinderPlus, cite:

> Feldgarden M, Brover V, Gonzalez-Escalona N, et al. *AMRFinderPlus and the Reference Gene Catalog facilitate examination of the genomic links among antimicrobial resistance, stress response, and virulence.* Sci Rep. 2021;11(1):12728. doi:10.1038/s41598-021-91456-0

Report the software and database versions with `amrfinder -V`.

Repository: <https://github.com/ncbi/amr> · Documentation: <https://github.com/ncbi/amr/wiki>

## More Information

### Installation and database

The course machine already has the AMRFinderPlus database at:

```text
/home/biouser3/course/shared/data/p7/amrfinderplus_db
```

The directory contains the versioned release `2026-10-29.1` and a `latest` symlink to that release. The practical uses the symlink through `--database`.

On a new Linux or macOS machine, install the software in a Conda environment:

```bash
conda create -y -c conda-forge -c bioconda \
  -n amrfinder --strict-channel-priority ncbi-amrfinderplus
conda activate amrfinder
```

On Windows, use WSL2 (Ubuntu). Installation on macOS with an ARM processor may require an alternative procedure; consult the [NCBI AMRFinderPlus wiki](https://github.com/ncbi/amr/wiki).

To download or update a database on another machine:

```bash
amrfinder_update --database /home/biouser3/course/shared/data/p7/amrfinderplus_db
```

Database updates require internet access. Do not update the course database during the practical; use the prepared release so results are reproducible.

### Input modes and Bakta files

AMRFinderPlus accepts nucleotide input (`-n`), protein input (`-p`), or combined nucleotide, protein and GFF input (`-n`, `-p` and `-g`). Its combined mode is recommended by NCBI for the most sensitive search because it can use protein BLAST and HMMER results alongside nucleotide searches.

| Bakta file | Option | Use                                                                                   |
| ---------- | ------ | ------------------------------------------------------------------------------------- |
| `.fna`     | `-n`   | Genome nucleotide sequence.                                                           |
| `.faa`     | `-p`   | Predicted proteins.                                                                   |
| `.gff3`    | `-g`   | Coordinates and feature annotations used to associate proteins with genome locations. |
| `.gbff`    | —      | Not used in the combined Bakta command shown here.                                    |

The annotated files for a complete genome are in the same directory as its `.fna`. For a combined run, use all three compatible files:

```bash
FAA="${COMPLETE_GENOME%.fna}.faa"
GFF3="${COMPLETE_GENOME%.fna}.gff3"

amrfinder \
  --nucleotide "$COMPLETE_GENOME" \
  --protein "$FAA" \
  --gff "$GFF3" \
  --annotation_format bakta \
  --organism Enterococcus_faecium \
  --plus \
  --name "$COMPLETE_ID" \
  --threads 4 \
  --output "$RESULTS_DIR/complete_${COMPLETE_ID}_bakta.tsv"
```

`--annotation_format bakta` tells AMRFinderPlus how to match identifiers between Bakta's protein FASTA and GFF3. The original guide notes that this format support is experimental. Do not supply `.gbff` in place of `-p` or `-g`; if only a GenBank file is available, check the installed version's help for supported annotation formats.

This annotated combined run is an optional comparison, not the primary Shovill-versus-complete comparison. It adds protein-based and `--plus` results, so its output is not directly equivalent to the nucleotide-only runs.

### Compare the two assemblies

Open the two nucleotide-only TSV files and compare the detected elements and their locations:

```bash
column -t -s $'\t' "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv" | less -S
column -t -s $'\t' "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv" | less -S
```

You can compare the number of reported rows with:

```bash
wc -l "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv" \
      "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv"
```

Compare `Element symbol`, `Type`, `Subtype`, `Method`, coverage, identity and `Contig id`. Differences may reflect assembly fragmentation, sequence content, nucleotide versus protein evidence, or AMRFinderPlus's curated database. A hit in a complete genome may map to a named chromosome or plasmid record; Shovill contig names do not identify the physical molecule on their own.

For comparison with the optional Bakta combined run, check whether protein/HMM evidence or `--plus` adds rows. Keep this distinction clear: the combined run uses additional input and categories, so differences do not by themselves mean the nucleotide-only run is incorrect.

### Example using short reads

AMRFinderPlus does not accept FASTQ reads directly. Assemble paired-end Illumina reads first, for example with SPAdes:

```bash
conda install -n amrfinder -c conda-forge -c bioconda spades
spades.py --isolate \
  -1 reads_R1.fastq.gz \
  -2 reads_R2.fastq.gz \
  -o spades_out

amrfinder \
  --nucleotide spades_out/contigs.fasta \
  --organism Enterococcus_faecium \
  --name sample \
  --output "$RESULTS_DIR/amrfinder_reads.tsv"
```

Fragmented assemblies may produce more `PARTIAL_CONTIG_END` hits for genes truncated at contig boundaries.

### Useful options

| Option                      | Function                                                                                                                 |
| --------------------------- | ------------------------------------------------------------------------------------------------------------------------ |
| `-n`, `--nucleotide`        | Input nucleotide assembly.                                                                                               |
| `-p`, `--protein`           | Input protein FASTA.                                                                                                     |
| `-g`, `--gff`               | GFF annotation file.                                                                                                     |
| `-a`, `--annotation_format` | Annotation format, such as `bakta`, `prokka`, `pgap` or `genbank`.                                                       |
| `-O`, `--organism`          | Curated organism for point mutation searches and filtering; `amrfinder -l` lists valid values.                           |
| `--plus`                    | Include stress-resistance and virulence genes where available.                                                           |
| `-V`                        | Show software and database versions.                                                                                     |
| `--name`                    | Add a sample-name column.                                                                                                |
| `-o`, `--output`            | Output TSV file.                                                                                                         |
| `--threads`                 | Number of threads.                                                                                                       |
| `--nucleotide_output`       | Write nucleotide regions identified in the input assembly.                                                               |
| `--protein_output`          | Write identified proteins selected from the input protein FASTA.                                                         |
| `--mutation_all`            | Write genotypes at all positions screened for point mutations.                                                           |
| `-i`, `--ident_min`         | Minimum amino-acid identity. Explicitly setting this overrides curated thresholds; avoid changing without justification. |
| `-c`, `--coverage_min`      | Minimum proportion of reference covered; default is 0.5.                                                                 |
| `--print_node`              | Include the assigned AMRFinderPlus hierarchy node.                                                                       |

Use `amrfinder -h` for the installed version's complete option list. For the primary comparison, leave identity and coverage thresholds at their defaults.

Record the software and database versions with `amrfinder -V`. The prepared course database currently points to release `2026-10-29.1`; do not update it during the comparison.

### Expected output

AMRFinderPlus writes a tab-separated table with one row per detected gene or mutation.

| Column                                                                   | Meaning                                                                       |
| ------------------------------------------------------------------------ | ----------------------------------------------------------------------------- |
| `Name`                                                                   | Sample identifier, when `--name` is used.                                     |
| `Protein id`                                                             | Protein or sequence identifier.                                               |
| `Contig id`, `Start`, `Stop`, `Strand`                                   | Sequence record, coordinates and strand of the hit.                           |
| `Element symbol`                                                         | Gene symbol or mutation, for example `gyrA_T86A`.                             |
| `Element name`                                                           | Full element name.                                                            |
| `Scope`                                                                  | `core` or `plus`.                                                             |
| `Type`, `Subtype`                                                        | Category such as `AMR`, `STRESS` or `VIRULENCE`, and a more specific subtype. |
| `Class`, `Subclass`                                                      | Antimicrobial class and subclass associated with the element.                 |
| `Method`                                                                 | Evidence/method used to identify the hit; see below.                          |
| `Target length`, `Reference sequence length`                             | Query and reference lengths.                                                  |
| `% Coverage of reference`, `% Identity to reference`, `Alignment length` | Alignment coverage, identity and length.                                      |
| `Closest reference accession`, `Closest reference name`                  | Closest database reference.                                                   |
| `HMM accession`, `HMM description`                                       | Associated HMM, when available.                                               |

#### `Method` values

| Value                | Meaning                                                                   |
| -------------------- | ------------------------------------------------------------------------- |
| `ALLELE`             | 100% identity over 100% of a named allele.                                |
| `EXACT`              | 100% identity over 100% of a database protein that is not a named allele. |
| `BLAST`              | Alignment over 90% of the length and over 90% identity.                   |
| `PARTIAL`            | Alignment 50–90% of the length, over 90% identity, not at a contig edge.  |
| `PARTIAL_CONTIG_END` | Partial hit at a contig edge; may reflect assembly fragmentation.         |
| `HMM`                | HMM-only hit that does not meet the BLAST criteria.                       |
| `INTERNAL_STOP`      | Internal stop codon; evaluated only with nucleotide input.                |
| `POINT`              | Point mutation.                                                           |

Method suffixes `P`, `X` and `N` indicate protein, translated nucleotide (BLASTX) and nucleotide evidence, respectively.

For readability and selected columns:

```bash
column -t -s $'\t' "$RESULTS_DIR/shovill_${SHOVILL_ID}.tsv" | less -S

awk -F'\t' 'NR==1{for(i=1;i<=NF;i++)h[$i]=i; next}
            {print $h["Contig id"],$h["Element symbol"],$h["Class"],$h["Method"]}' \
    "$RESULTS_DIR/complete_${COMPLETE_ID}.tsv" | column -t
```

### Common problems

| Problem                                       | Cause or solution                                                                                                                    |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Protein ID is not in the GFF file             | Protein and GFF identifiers do not match. Use the correct Bakta files with `--annotation_format bakta`, or run nucleotide-only mode. |
| No point mutations appear                     | Check `--organism Enterococcus_faecium` and confirm the organism is supported.                                                       |
| Database cannot be found                      | Check the `--database` path points to the prepared database release (or its `latest` symlink).                                       |
| Error caused by nucleotide contig identifiers | `makeblastdb` does not accept identifiers beginning with `?`, containing `,,` or tabs, or ending in `;`, `~`, `,` or `.`.            |
| `PARTIAL_CONTIG_END` hits appear              | The gene may be truncated by assembly fragmentation; inspect the assembly and contig boundary.                                       |
| Database update fails                         | Updating requires internet access. The prepared course database does not need to be updated for this exercise.                       |
| Installation fails on Mac ARM                 | Follow the platform-specific instructions in the NCBI wiki.                                                                          |
