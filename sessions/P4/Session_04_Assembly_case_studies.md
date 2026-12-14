# Practical 4: Reading and rescuing assembly output

**Instructors:** Francesc Coll and Carlos Serna

## Table of Contents

1. [Introduction](#introduction)
2. [Find the two assemblies](#find-the-two-assemblies)
3. [Introduction to AMRFinderPlus](#intro-to-amrfinderplus)
4. [Case study 1: AMRFinderPlus on Illumina and Hybrid assemblies](#case-study-1-amr)
5. [Case study 1: Identifying mobile genetic elements (MGEs)](#case-study-1-mges)
6. [Case study 2: AMRFinderPlus to identify multiple copies of acquired ARGs (Optional)](#case-study-2)
7. [Case study 3: AMRFinderPlus on the Illumina and hybrid assemblies of your assigned enterococcus strain (Optional)](#case-study-3)

## Introduction <a name="introduction"></a>

In Practical 3, CheckM2 estimated **100.0% completeness** for the Shovill assembly of *Enterococcus faecium* VREN1631.

A genome can score highly for completeness and still be split across many contigs. Look at the **Bandage** graphs below. The short-read assembly in panel A is highly fragmented. In panel B, Flye used long reads to reconstruct longer, more continuous stretches of the same genome.

| A. Shovill · Illumina short reads | B. Flye · Nanopore long reads |
|:---:|:---:|
| ![Shovill graph with a dense centre, many connected segments and small separate components.](images/VREN1631_Shovill_Bandage.png) | ![Flye graph with a large green loop, a smaller blue loop and several separate segments.](images/VREN1631_Flye_Bandage.png) |

*Figure 1. Two assemblies of VREN1631 from Practical 3. Each coloured segment represents assembled sequence.*

Today you will compare two AMRFinderPlus reports for VREN1631. One uses the Shovill draft in panel A and the other uses a separate published assembly of the same isolate. In Practical 7, we will explore typing, antimicrobial resistance (AMR) and plasmid annotation.

## Find the two assemblies <a name="find-the-two-assemblies"></a>

In the **VM terminal**, replace `casebe` with your own folder name. Start in your personal `work` folder.

```bash
cd ~/course/users/casebe/work
pwd
```

The path should end in your folder name followed by `/work`. Check that you can see both files.

```bash
ls -lh ../shared/data/p3/shovill_backups/ERR1557082/contigs.fa
ls -lh ../shared/data/p4/GCF_058071585.1.fna
```

- **Shovill draft.** The first file is a shared copy of the assembly you made in Practical 3 from Illumina run `ERR1557082`.
- **Published assembly.** The second file is the VREN1631 genome deposited under accession `GCF_058071585.1`.

## Introduction to AMRFinderPlus <a name="intro-to-amrfinderplus"></a>

During this practical we will compare the AMR genetic determinants identified by AMRFinderPlus on both the Shovill draft assembly (i.e. that obtained from Illumina reads) and hybrid assemblies (i.e. closed genomes).

[AMRFinderPlus](https://www.ncbi.nlm.nih.gov/pathogens/antimicrobial-resistance/AMRFinder/) is a bioinformatics tool from the NCBI for detecting antimicrobial resistance (AMR) genes and resistance-associated mutations in bacterial genomes or protein sequences. You can use the commands below to run AMRFinderPlus on any bacterial genome assembly. 

First, activate the AMRFinderPlus environment.

```bash
conda activate amrfinder
```

Execute the three commands below to list all named parameters, see software and database versions, and see list of supported organisms:

```bash
amrfinder -h # list all named parameters, 
amrfinder -V # software and database versions
amrfinder -l # see list of supported organisms
```

Next, generate the AMRFinderPlus report from the Shovill contigs generated for *Enterococcus faecium* VREN1631 strain.

```bash
amrfinder -n ../shared/data/p3/shovill_backups/ERR1557082/contigs.fa \
  --threads 2 -O Enterococcus_faecium -o ../results/VREN1631.illumina_assembly.amrfinder.tsv
```

On the command above, the key parameters used are:

- `-n`: genome in nucleotide format (`.fna`).  
- `-O Enterococcus_faecium`: specified organism species.
- `-o`: output file (if omitted, results are printed to the screen).

The report is a tab-separated file. Use `cut` to display the contig, the start and stop positions, the gene symbol and the sequence name. Each row describes one match.

```bash
cut -f2,3,4,6,7,16 ../results/VREN1631.illumina_assembly.amrfinder.tsv
```

*Table 1. AMRFinderPlus matches in the Shovill draft of VREN1631.*

| Contig id | Start | Stop | Gene symbol | Sequence name |
| --- | ---: | ---: | --- | --- |
| `contig00004` | 79633 | 80178 | `aac(6')-I` | aminoglycoside 6'-N-acetyltransferase |
| `contig00030` | 27903 | 29378 | `msr(C)` | ABC-F type ribosomal protection protein Msr(C) |
| `contig00056` | 1141 | 1932 | `aph(3')-IIIa` | aminoglycoside O-phosphotransferase APH(3')-IIIa |
| `contig00056` | 2028 | 2567 | `sat4` | streptothricin N-acetyltransferase Sat4 |
| `contig00056` | 2567 | 3472 | `ant(6)-Ia` | aminoglycoside nucleotidyltransferase ANT(6)-Ia |
| `contig00056` | 6734 | 7468 | `erm(B)` | 23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B) |
| `contig00110` | 2587 | 3081 | `dfrG` | trimethoprim-resistant dihydrofolate reductase DfrG |

## Case study 1: AMRFinderPlus on Illumina and hybrid assemblies <a name="case-study-1-amr"></a>

Tetracycline resistance in *E. faecium* is primarily mediated by ribosomal protection proteins encoded by *tet(M)* and efflux pumps encoded by *tet(L)*. *tet(M)* is among the most prevalent tetracycline resistance genes in this species and is often carried on mobile genetic elements (MGEs). The authors of a [recent study](https://www.biorxiv.org/content/10.64898/2026.06.08.729070v1.full) identified many false negatives when predicting tetracycline resistance using AMRFinderPlus . In this exercise, we will interrogate Illumina and hybrid assemblies to investigate the source of tetracycline genotype-phenotype discrepancies.

First, we will investigate the resistance markers found by AMRFinderPlus on the Illumina assembly of VREN1631 strain, which is tetracycline resistant phenotypically with an MIC of ≥16 µg/mL (above of tetracycline ECOFF > 4 µg/mL).

**❓ Question**
Has AMRFinderPlus identified any *tet* genes that could explain the phenotypic tetracycline resistance of this strain?

```bash
cut -f2,3,4,6,7,16 ../results/VREN1631.illumina_assembly.amrfinder.tsv
```

Next, we will lower the minimum coverage to detect an AMR gene with AMRFinder down to 30% (--coverage_min 0.3) from the default 50% to see if any partial AMR gene is identified by AMRFinder:

```bash
amrfinder -n ../shared/data/p3/shovill_backups/ERR1557082/contigs.fa \
  --threads 2 -O Enterococcus_faecium --coverage_min 0.3 -o ../results/VREN1631.illumina_assembly.amrfinder.0.3.tsv
```

```bash
cut -f2,3,4,6,7,16 ../results/VREN1631.illumina_assembly.amrfinder.0.3.tsv
```

Check which AMR determinants are additionally found when lowering the minimum coverage of the reference AMR genes: 

```bash
diff ../results/VREN1631.illumina_assembly.amrfinder.tsv \
     ../results/VREN1631.illumina_assembly.amrfinder.0.3.tsv | cut -f2,3,4,6,7,16
```

**❓ Question**
Has AMRFinderPlus identified any *tet* genes after lowering the minimum gene coverage threshold? with what coverage?

Having recovered apparent partial copies of *tet(M)* in the Illumina assembly of strain VREN1631, the authors of the [mentioned study](https://www.biorxiv.org/content/10.64898/2026.06.08.729070v1.full) decided to sequence the same strain with ONT and generate hybrid assemblies (what we did in the previous practical), with goal of resolving the structure of the apparent *tet(M)* genes present in the genome of this strain. Now, run AMRFinderPlus on the hybrid assembly of strain VREN1631 (published [here](https://www.ncbi.nlm.nih.gov/datasets/genome/GCF_058071585.1/) and available on the shared data folder"

```bash
amrfinder -n ../shared/data/p4/GCF_058071585.1.fna \
  --threads 2 -O Enterococcus_faecium -o ../results/VREN1631.hybrid_assembly.amrfinder.tsv
```

Display the same six columns as in Table 1.
```bash
cut -f2,3,4,6,7,16 ../results/VREN1631.hybrid_assembly.amrfinder.tsv
```

*Table 2. *tet* genes identified by AMRFinderPlus in the hybrid assembly of strain VREN1631 (`GCF_058071585.1`).*

| Contig id | Start | Stop | Element symbol | Element name | % Coverage of reference |
|---|---|---|---|---|---|
| NZ_CM176512.1 | 63450 | 63944 | dfrG | trimethoprim-resistant dihydrofolate reductase DfrG | 100.00 |
| NZ_CM176512.1 | 64219 | 65343 | tet(M) | tetracycline resistance ribosomal protection protein Tet(M) | 58.69 |
| NZ_CM176512.1 | 1740045 | 1741961 | tet(M) | tetracycline resistance ribosomal protection protein Tet(M) | 100.00 |
| NZ_CM176512.1 | 2297940 | 2298485 | aac(6')-I | aminoglycoside 6'-N-acetyltransferase | 100.00 |
| NZ_CM176512.1 | 2738554 | 2740029 | msr(C) | ABC-F type ribosomal protection protein Msr(C) | 100.00 |
| NZ_JBYRGH010000002.1 | 279428 | 280219 | aph(3')-IIIa | aminoglycoside O-phosphotransferase APH(3')-IIIa | 100.00 |
| NZ_JBYRGH010000002.1 | 280315 | 280854 | sat4 | streptothricin N-acetyltransferase Sat4 | 100.00 |
| NZ_JBYRGH010000002.1 | 280854 | 281759 | ant(6)-Ia | aminoglycoside nucleotidyltransferase ANT(6)-Ia | 100.00 |
| NZ_JBYRGH010000002.1 | 285021 | 285755 | erm(B) | 23S rRNA (adenine(2058)-N(6))-methyltransferase Erm(B) | 100.00 |

Table 2 only included acquired antibiotic resistance genes (ARGs) for simplicity, but the AMRFinderPlus report also includes AMR point mutations in chromosomal genes. From the location of such mutations we can infer that the chromosome is labelled with contig ID *NZ_CM176512.1*.

**❓ Question**
Has AMRFinderPlus identified any *tet* genes in the hybrid assemblies? How many copies and with what coverage?

```bash
cut -f2,3,4,6,7,13,16 ../results/VREN1631.hybrid_assembly.amrfinder.tsv | grep "tet"
```

*Table 3. The two matches for `tet(M)` in the hybrid assembly. Column headings have been added for clarity.*

| Contig id | Start | Stop | Element symbol | Element name | Method | % Coverage of reference |
|---|---|---|---|---|---|---|
| NZ_CM176512.1 | 64219 | 65343 | tet(M) | tetracycline resistance ribosomal protection protein Tet(M) | PARTIALX | 58.69 |
| NZ_CM176512.1 | 1740045 | 1741961 | tet(M) | tetracycline resistance ribosomal protection protein Tet(M) | EXACTX | 100.00 |

`PARTIALX` indicates a partial match to the reference protein. `EXACTX` indicates an exact, full-length match.

**❓ Question**
Based on the results of AMRFinderPlus from Illumina and hybrid assemblies, which results would you trust more? what could explain the lack of full *tet(M)* detection in the Illumina assemblies?

Close the AMRFinderPlus environment.

```bash
conda deactivate
```

## Case study 1: Identifying mobile genetic elements (MGEs) <a name="case-study-1-mge"></a>

We’ve seen two matches for *tet(M)* in the hybrid assembly. Now let’s take a look at their genomic context to determine what mobile genetic element (MGE) may be carrying each *tet(M)* copy.

[ICEscreen](https://doi.org/10.1093/nargab/lqac079) looks for groups of **signature proteins** (SPs) that are characteristic of mobile genetic elements. You’ll see two types of element in the VREN1631 report.

- **ICE** stands for *integrative and conjugative element*.
- **IME** stands for *integrative and mobilisable element*.

Activate the `icescreen` environment.

```bash
conda activate icescreen
```

For this part of the practical, we’ve provided an annotated copy of the VREN1631 hybrid assembly. You’ll learn more about genome annotation in later practical sessions.

```bash
icescreen -g ../shared/data/p4/VREN1631_gb/ -p bacillota -j 2 -o ../results/
```

ICEscreen lists its predictions in a tab-separated file. Each row describes one predicted element.

```bash
cut -f1,3,4,20,21 ../results/ICEscreen_results/VREN1631/detected_mobile_elements/VREN1631_detected_ME.tsv 
```

In Table 4, **Start** marks the beginning of the first signature protein gene and **Stop** marks the end of the last one. These positions give us a rough idea of where each element lies. We’d need more information to establish its exact boundaries.

*Table 4. Predicted mobile genetic elements in VREN1631. Coordinates are in base pairs (bp).*

| ICE_IME_id | Genome_accession | Category_of_element | Start_of_most_upstream_SP | Stop_of_most_downstream_SP |
|---|---|---|---|---|
| ID_1 | NZ_CM176512.1 | Complete ICE (C+R+V+I) | 47522 | 69141 |
| ID_2 | NZ_CM176512.1 | Complete IME (R+I with # CDS between SP <= 14) | 711553 | 714224 |
| ID_3 | NZ_CM176512.1 | Complete ICE with Pseudo (I+C+R+V[Pseudo]) | 888607 | 952004 |
| ID_4 | NZ_CM176512.1 | Complete ICE (I+V+R+C) | 1576910 | 1608837 |
| ID_5 | NZ_CM176512.1 | Complete IME (I+R with # CDS between SP <= 14) | 1735677 | 1738290 |
| ID_6 | NZ_CM176512.1 | Complete IME (R+I with # CDS between SP <= 14) | 2781295 | 2790151 |
| ID_7 | NZ_CM176512.1 | Complete ICE (C+R+V+I) | 2795037 | 2855749 |

Remember that the chromosome is labelled with the Genome_accession *NZ_CM176512.1*

**❓ Question**
Compare the positions of the two *tet(M)* matches in Table 3 (coordinates of *tet(M)* genes detected by AMRFinderPlus) with those in Table 4 (coordinates of ICE/IME elements detected by ICEScreen). What do you notice? Look back at Figure 1 and discuss how duplication and fragmentation of *tet(M)* copies might have affected their detection from Shovill/Illumina assemblies.

![Chromosome alignment with IVR212 in blue, VREN0576 and VREN1631 in grey, and two regions enlarged above the alignment.](images/Garcia_Gonzalez_2026_Fig2B.png)

*Figure 2. Genomic context of tet(M) in three Enterococcus faecium isolates. The chromosome scale refers to IVR212. The grey tracks show how VREN0576 and VREN1631 align to it. Reproduced from Figure 2B of García-Gonzalez et al. (2026).*

García-Gonzalez N, Ferragud R, Blane B, Kim JI, Török ME, Harrison EM, Gouliouris T and Coll F. [Accounting for allelic diversity and multicopy gene detection improves the accuracy of antibiotic resistance genotypic determination](https://doi.org/10.64898/2026.06.08.729070). *bioRxiv*, 18 June 2026, version 1. [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

Close the ICEscreen environment.

```bash
conda deactivate
```

## Case study 2: AMRFinderPlus to identify multiple copies of acquired ARGs (Optional) <a name="#case-study-2"></a>

Now, run AMRFinderPlus for the genomes of another two *E. faecium* strains with multiple copies of acquired ARGs, and investigate how well such genes can be recovered from Illumina and hybrid assemblies.

- Strain K70-1a, isolated from the faeces of cattle (*Bos taurus*) in Switzerland, see [original publication](https://www.frontiersin.org/journals/microbiology/articles/10.3389/fmicb.2023.1150070/full). Illumina run accession: SRR23190411. Hybrid assembly accession: GCF_028335585.1.

```bash
amrfinder -n ../shared/data/p3/prepared_assemblies/GCF_028335585.1.fasta \
  --threads 2 -O Enterococcus_faecium -o ../results/K70-1a.hybrid_assembly.amrfinder.tsv
```

```bash
amrfinder -n ../shared/data/p3/shovill_backups/SRR23190411/contigs.fa \
  --threads 2 -O Enterococcus_faecium -o ../results/K70-1a.illumina_assembly.amrfinder.tsv
```

- Strain F88, isolated from a flowing surface water in Switzerland, see [original publication](https://journals.asm.org/doi/10.1128/aac.01083-21). Illumina run accession: SRR14507753. Hybrid assembly accession: GCF_019175425.1.

```bash
amrfinder -n ../shared/data/p3/prepared_assemblies/GCF_019175425.1.fasta \
  --threads 2 -O Enterococcus_faecium -o ../results/F88.hybrid_assembly.amrfinder.tsv
```

```bash
amrfinder -n ../shared/data/p3/shovill_backups/SRR14507753/contigs.fa \
  --threads 2 -O Enterococcus_faecium -o ../results/F88.illumina_assembly.amrfinder.tsv
```

## Case study 3: AMRFinderPlus on the Illumina and hybrid assemblies of your assigned enterococcus strain (Optional) <a name="#case-study-3"></a>

If you have time, compare your Shovill assembly from Practical 3 with the complete reference genome for the same isolate, just as we did for VREN1631.




