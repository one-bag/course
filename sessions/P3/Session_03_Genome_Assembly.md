# Practical 3: *De novo* assembly and assembly quality control

**Instructors:** Carlos Serna and Francesc Coll

Connect to the course VM by SSH (**Terminal 1**). On Windows, you can use **MobaXterm**. Start an SSH session with host `bioroom.uv.es` and username `biouser3`.

<details markdown="1">
<summary><strong>Find your assigned samples</strong></summary>

Your Illumina run ID appears below your name. Enter your results in your row of the <a href="https://docs.google.com/spreadsheets/d/1ZuWC61z_UA6x96hCbZiARBgGHX4nXh6wsIY-KS1wdeM/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">class sheet</a>.

| Name and run ID | Illumina FASTQ (R1 and R2) | Hybrid assembly FASTA |
| --- | --- | --- |
| Adrián Pedreira<br>`SRR23190411` | `SRR23190411_1_filt.fastq.gz`<br>`SRR23190411_2_filt.fastq.gz` | `GCF_028335585.1.fasta` |
| Carlos Velasco<br>`SRR13273161` | `SRR13273161_1_filt.fastq.gz`<br>`SRR13273161_2_filt.fastq.gz` | `GCF_016406485.1.fasta` |
| Claudia Guerrero<br>`SRR26465536` | `SRR26465536_1_filt.fastq.gz`<br>`SRR26465536_2_filt.fastq.gz` | `GCF_038441125.1.fasta` |
| Elena Hernández<br>`SRR13308469` | `SRR13308469_1_filt.fastq.gz`<br>`SRR13308469_2_filt.fastq.gz` | `GCF_016415365.1.fasta` |
| Elza Elizabete Liepina<br>`SRR22302543` | `SRR22302543_1_filt.fastq.gz`<br>`SRR22302543_2_filt.fastq.gz` | `GCF_026409165.1.fasta` |
| Eva Ramírez<br>`DRR427977` | `DRR427977_1_filt.fastq.gz`<br>`DRR427977_2_filt.fastq.gz` | `GCF_040369085.1.fasta` |
| Isabel Cerezo<br>`DRR427953` | `DRR427953_1_filt.fastq.gz`<br>`DRR427953_2_filt.fastq.gz` | `GCF_040372185.1.fasta` |
| Jazmin Conway<br>`SRR14507753` | `SRR14507753_1_filt.fastq.gz`<br>`SRR14507753_2_filt.fastq.gz` | `GCF_019175425.1.fasta` |
| Johanna Elizabeth Ku<br>`SRR16805073` | `SRR16805073_1_filt.fastq.gz`<br>`SRR16805073_2_filt.fastq.gz` | `GCA_045160005.1.fasta` |
| Juana María González<br>`SRR19612304` | `SRR19612304_1_filt.fastq.gz`<br>`SRR19612304_2_filt.fastq.gz` | `GCF_023299325.1.fasta` |
| Lauren Woolfe<br>`SRR17662729` | `SRR17662729_1_filt.fastq.gz`<br>`SRR17662729_2_filt.fastq.gz` | `GCF_023375425.1.fasta` |
| Marta Selma<br>`SRR19612302` | `SRR19612302_1_filt.fastq.gz`<br>`SRR19612302_2_filt.fastq.gz` | `GCF_023299725.1.fasta` |
| Minja Stevanović<br>`SRR12969360` | `SRR12969360_1_filt.fastq.gz`<br>`SRR12969360_2_filt.fastq.gz` | `GCF_018219325.1.fasta` |
| Natalia Seco<br>`SRR15725496` | `SRR15725496_1_filt.fastq.gz`<br>`SRR15725496_2_filt.fastq.gz` | `GCF_021398505.1.fasta` |
| Nicoline Munk<br>`ERR15204808` | `ERR15204808_1_filt.fastq.gz`<br>`ERR15204808_2_filt.fastq.gz` | `GCF_965641755.1.fasta` |
| Saba Kobakhidze<br>`SRR32500639` | `SRR32500639_1_filt.fastq.gz`<br>`SRR32500639_2_filt.fastq.gz` | `GCF_046119215.1.fasta` |
| Sara Fajardo<br>`SRR32500643` | `SRR32500643_1_filt.fastq.gz`<br>`SRR32500643_2_filt.fastq.gz` | `GCF_046119235.1.fasta` |
| Tiina Autio<br>`SRR22998460` | `SRR22998460_1_filt.fastq.gz`<br>`SRR22998460_2_filt.fastq.gz` | `GCA_043302005.1.fasta` |
| Tinatin Elbakidze<br>`SRR26465558` | `SRR26465558_1_filt.fastq.gz`<br>`SRR26465558_2_filt.fastq.gz` | `GCF_038441145.1.fasta` |
| Víctor López<br>`SRR13267350` | `SRR13267350_1_filt.fastq.gz`<br>`SRR13267350_2_filt.fastq.gz` | `GCF_015999605.1.fasta` |
| Zoe Pasetsky<br>`SRR13284699` | `SRR13284699_1_filt.fastq.gz`<br>`SRR13284699_2_filt.fastq.gz` | `GCF_016406345.1.fasta` |

</details>

<details markdown="1">
<summary><strong>Find your VM folder</strong></summary>

Find your name below and enter your folder name in **Your folder** at the top of the course page. If you’re using the downloaded guide, replace `casebe` in the commands with your folder name.

| Name | VM folder |
| --- | --- |
| Adrián Pedreira | `adpeba` |
| Carlos Velasco | `cavere` |
| Claudia Guerrero | `clgupe` |
| Elena Hernández | `elheam` |
| Elza Elizabete Liepina | `elli` |
| Eva Ramírez | `evraar` |
| Isabel Cerezo | `isceor` |
| Jazmin Conway | `jaco` |
| Johanna Elizabeth Ku | `joku` |
| Juana María González | `jugoru` |
| Lauren Woolfe | `lawo` |
| Marta Selma | `masero` |
| Minja Stevanović | `mist` |
| Natalia Seco | `naseal` |
| Nicoline Munk | `nimumi` |
| Saba Kobakhidze | `sako` |
| Sara Fajardo | `safahe` |
| Tiina Autio | `tiau` |
| Tinatin Elbakidze | `tiel` |
| Víctor López | `viloma` |
| Zoe Pasetsky | `zopa` |

</details>

## Table of Contents

1. [Introduction](#introduction)
2. [Find your filtered reads](#find-your-filtered-reads)
3. [Assemble the Illumina reads with Shovill](#assemble-the-illumina-reads-with-shovill)
   - [3.1 Run the assembly](#31-run-the-assembly)
   - [3.2 Inspect the FASTA](#32-inspect-the-fasta)
     - [Explore your graph in Bandage](#explore-your-graph-in-bandage-optional) **(optional)**
4. [Long-read and hybrid assemblies](#long-read-and-hybrid-assemblies)
   - [4.1 Explore Flye and Unicycler](#41-explore-flye-and-unicycler)
     - [Try a long-read assembly with Flye](#try-a-long-read-assembly-with-flye-optional) **(optional)**
     - [How does a hybrid assembly work?](#how-does-a-hybrid-assembly-work)
   - [4.2 Copy and inspect your assigned FASTA](#42-copy-and-inspect-your-assigned-fasta)
5. [Evaluate the assemblies with QUAST](#evaluate-the-assemblies-with-quast)
   - [5.1 Generate the report](#51-generate-the-report)
   - [5.2 Read the results](#52-read-the-results)
6. [Check completeness and contamination](#check-completeness-and-contamination)
   - [6.1 Look for conserved genes with BUSCO](#61-look-for-conserved-genes-with-busco)
   - [6.2 Estimate genome quality with CheckM2](#62-estimate-genome-quality-with-checkm2)
7. [Species check with sylph](#species-check-with-sylph-optional) **(optional)**
8. [Review your assembly](#review-your-assembly)

## Introduction

In Practical 1, you opened a FASTQ file and looked at the bases and quality scores for one read. Now think about all the reads from that isolate. How can we work out which stretches of DNA belong together? Reconstructing longer sequences from those reads is called **genome assembly**.

Take two short sequences, `ACCTGGA` and `TGGATAC`. The first ends in `TGGA` and the second begins with those same four bases. If they come from the same part of the genome, they fit together as `ACCTGGATAC`. In ***de novo* assembly**, the assembler uses sequence shared across many reads to infer how they fit together. Each continuous stretch of assembled sequence is called a **contig**.

The left panel of Figure 1 shows how reads can form contigs. In the right panel, the reads are aligned to an existing **reference genome**. At each position the reads cover, their bases can be compared to infer a consensus sequence. Today we’ll use the *de novo* approach.

![Short reads joined into contigs on the left and aligned along a reference sequence on the right.](images/GA1.png)

*Figure 1. Two ways to reconstruct sequence from reads. The coloured lines are reads. The long blue line in the right panel represents the reference genome.* [Figure from the Wellcome Connecting Science AMR course](https://github.com/WCSCourses/AMR_2026/blob/f69e39b100fc73b813e644e7ec1e29c9008aa1cb/course_modules_2026/GA1.png)

Why might an assembler stop extending a contig? Imagine that the same sequence occurs in two places in the genome. A short read that falls entirely inside the repeat fits in either place. A long read that spans the repeat and reaches unique sequence on both sides can show which regions belong together. Later you’ll compare your short-read assembly with a published complete genome assembly from the same isolate.

## Find your filtered reads

Today we’ll assemble genomes of *Enterococcus faecium*. This bacterium can live in the gut of humans and other animals, and some strains cause infections in hospitals. Its genome is roughly **3 million base pairs (3 Mb)**. Keep that number in mind when you look at the total length of your contigs later.

In Practical 1 you used Illumina reads from the TB panel and explored *E. faecium* with Nanopore long reads. For this practical, everyone receives a pair of **filtered Illumina FASTQ files** from an *E. faecium* isolate, whether or not you did the optional QC exercise. R1 and R2 contain reads from opposite ends of the same DNA fragments. You’ll use both files to assemble your isolate with Shovill.

Find your name in the class sheet. **R1 filename** and **R2 filename** identify your Illumina pair. **Hybrid assembly FASTA filename** gives the published assembly from that same isolate. You’ll collect it in section 4.2.

<a href="https://docs.google.com/spreadsheets/d/1ZuWC61z_UA6x96hCbZiARBgGHX4nXh6wsIY-KS1wdeM/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet for FASTQ assignments and assembly results</a>.

The worked example uses Carlos’s isolate **VREN1631** (Illumina run `ERR1557082`). On the course site, leave **Illumina run** at its default for sections 2 and 3. Then enter your own run ID and repeat both sections. In the downloaded guide, change the ID in the filenames and output folder yourself. You’ll use both Shovill assemblies in the quality checks.

In the **VM terminal**, go to your personal `work` folder. Replace `casebe` with your own folder name throughout this practical.

```bash
cd ~/course/users/casebe/work
```

Check your current directory.

```bash
pwd
```

The path should end in your folder name followed by `/work`. From here, list the filtered Illumina files in the shared class folder.

```bash
ls ../shared/data/p3/FASTQ_filt/*_[12]_filt.fastq.gz
```

Look for the run ID at the start of each filename. The two mates end in `_1_filt.fastq.gz` and `_2_filt.fastq.gz`.

Stay in `work`. Create one folder for the reads you’ll assemble and another for the reports you’ll produce later.

```bash
mkdir -p assembly3/reads ../results/assembly3
```

Copy both FASTQ files into your reads folder.

```bash
cp ../shared/data/p3/FASTQ_filt/ERR1557082_1_filt.fastq.gz \
  ../shared/data/p3/FASTQ_filt/ERR1557082_2_filt.fastq.gz assembly3/reads/
```

Activate the course environment.

```bash
conda activate onebag-assembly
```

Check the Shovill version. The course environment specifies version **1.1.0**.

```bash
shovill --version
```

## Assemble the Illumina reads with Shovill

### 3.1 Run the assembly

First return to your personal VM work folder and check the path. You should see your folder name followed by `/work`.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

Check that you have both mates for the run you’re about to assemble.

```bash
ls -lh assembly3/reads/
```

Shovill runs the short-read assembler SPAdes on your pair. SPAdes breaks reads into short strings of a fixed length, called *k*-mers, and uses the connections between them to build contigs. Shovill checks the draft against the reads and writes the resulting sequences to a new folder.

Run Shovill with the two mates. It writes the contigs and log to the folder named after the run.

```bash
shovill --R1 assembly3/reads/ERR1557082_1_filt.fastq.gz \
  --R2 assembly3/reads/ERR1557082_2_filt.fastq.gz \
  --cpus 2 --ram 6 --outdir assembly3/ERR1557082_shovill
```

The assembly can take several minutes. When Shovill prints **Final assembly contigs** and the shell prompt returns, you can inspect the contigs.

| Option | What it controls |
|---|---|
| `--R1`, `--R2` | Supply the filtered first and second mates, in that order. |
| `--cpus 2` | Give the job two CPU threads on the shared server. |
| `--ram 6` | Give Shovill a working-memory budget of 6 GB. |
| `--outdir` | Name of the folder where Shovill saves this sample’s assembly and log. |

### 3.2 Inspect the FASTA

List the files in the Shovill output folder.

```bash
ls -lh assembly3/ERR1557082_shovill
```

Open the first four lines of `contigs.fa` to see how Shovill stores a contig. The first line is its header and starts with `>`. The lines beneath it contain the DNA sequence, which can run over many lines.

```bash
head -n 4 assembly3/ERR1557082_shovill/contigs.fa
```

In this example Shovill lists the longest contigs first. You can see their lengths without scrolling through the DNA sequences by asking for just the first three headers.

```bash
grep -m 3 '^>' assembly3/ERR1557082_shovill/contigs.fa
```

Look for `len` in each header. It gives the length in base pairs. In the example below, the longest contig is 114,441 bp.

```text
>contig00001 len=114441 cov=28.4 corr=0 ...
>contig00002 len=108639 cov=29.3 corr=0 ...
>contig00003 len=99600 cov=26.3 corr=0 ...
```

Each contig has one header, so counting the lines that start with `>` tells you how many contigs are in the FASTA.

```bash
grep -c '^>' assembly3/ERR1557082_shovill/contigs.fa
```

Keep the count for each assembly. Later you’ll see how many contigs in each are at least 500 bp long.

The **FASTA** gives you the DNA sequence of each contig. The **assembly graph**, saved in `contigs.gfa`, shows how stretches of assembled sequence connect. If the reads support more than one path through a repeat, the graph can branch there and a contig may end at that point.

**Bandage** is a desktop program for exploring assembly graphs. Figure 2 shows the graph from the same Shovill run. Look for a junction where one path splits into two.

![VREN1631 Shovill graph in Bandage, with short segments and branching paths.](<images/Captura de pantalla 2026-12-07 a las 9.41.42.png>)

*Figure 2. Assembly graph from Carlos’s VREN1631 Shovill run.*

#### Explore your graph in Bandage (optional)

[Skip to long-read and hybrid assemblies](#long-read-and-hybrid-assemblies)

Figure 2 is enough for the class exercise. To explore your own graph, first download and install Bandage on your laptop. Use the SFTP browser in MobaXterm or another SFTP client to download `work/assembly3/ERR1557082_shovill/contigs.gfa` from your personal VM folder. For your assigned isolate, select the same file in its own Shovill folder. In Bandage, choose **File > Load graph**, select your `.gfa` file and click **Draw graph**. [Download Bandage](https://rrwick.github.io/Bandage/)

## Long-read and hybrid assemblies

### 4.1 Explore Flye and Unicycler

<a name="try-a-long-read-assembly-with-flye"></a>

#### Try a long-read assembly with Flye (optional)

[Skip to hybrid assembly](#how-does-a-hybrid-assembly-work)

Flye assembles a genome from long reads alone. If time allows, try it with Carlos’s Nanopore reads or your filtered reads from Practical 1.

<div class="admonition warning">
<p class="admonition-title"><strong>⚠ Warning</strong></p>
<p><strong>Run Flye in a second SSH terminal (Terminal 2).</strong> Keep Terminal 1 open for the rest of the practical. In MobaXterm, open a new SSH tab with the same login details.</p>
</div>

In **Terminal 2**, go to your personal `work` folder, check the path and activate the assembly environment.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

```bash
conda activate onebag-assembly
```

```bash
flye --version
```

The command below uses Carlos’s high-accuracy Nanopore reads (`--nano-hq`). To try your own reads from Practical 1, use `--nano-raw` for the older Nanopore data, give the path to your final `_keep90_min1k.fastq` file under `qc1/`, and use your Nanopore isolate ID in the output folder. [Flye guide to Nanopore input](https://github.com/mikolmogorov/Flye/blob/flye/docs/USAGE.md#oxford-nanopore)

```bash
flye --nano-hq ../shared/data/p3/FASTQ_filt/VREN1631_merged_keep90_min1k.fastq \
  --genome-size 3.2m --asm-coverage 40 \
  --threads 2 --out-dir assembly3/VREN1631_flye
```

> **Return to Terminal 1 and leave Flye running in Terminal 2.** Keep both terminals connected. You can continue straight away because [section 4.2](#42-copy-and-inspect-your-assigned-fasta) uses a FASTA already on the VM.

| Argument | What it controls |
|---|---|
| `--nano-hq`, `--nano-raw` | Select the input mode for the Nanopore reads and give the path to their FASTQ. |
| `--genome-size 3.2m` | Give Flye an approximate genome size of 3.2 million bases for this exercise. |
| `--asm-coverage 40` | Use up to about 40-fold coverage from the longest reads to build the initial assembly. Later stages use all the input reads. |
| `--threads 2` | Use two CPU threads on the VM. |
| `--out-dir` | Save the assembly, graph and log in a folder named for this isolate. |

A finished Flye run produces `assembly.fasta` and `assembly_graph.gfa`. Figure 3 shows Carlos’s finished graph in Bandage. Compare it with the Shovill graph for the same isolate in Figure 2.

![VREN1631 Flye graph in Bandage showing two prominent loops and smaller segments.](<images/Captura de pantalla 2026-12-07 a las 11.26.56.png>)

*Figure 3. The VREN1631 Flye graph. The FASTA contains three sequences. Flye flags two as circular and the third as repetitive. Smaller segments are also visible in the graph.*

#### How does a hybrid assembly work?

A **hybrid assembly** combines short and long reads from the **same isolate**. Unicycler first uses SPAdes to build an assembly graph from the Illumina pair. The short reads supply the sequence of the contigs. Where a repeat leaves several possible joins, a long read that spans the repeat can connect unique sequence on either side. Unicycler uses those long-read alignments to choose a supported path through the graph. Regions with insufficient support may remain in separate contigs. [Unicycler documentation](https://github.com/rrwick/Unicycler)

**For reference only.** We won’t run Unicycler in class. Read the command below to see how Carlos’s Illumina pair and Nanopore reads would be supplied together. If you use it in your own work, first check that both libraries came from the same isolate. Your assignments in Practicals 1 and 3 can refer to different isolates. Unicycler writes the contigs to `assembly.fasta` and the graph to `assembly.gfa` in the output folder.

```bash
unicycler -1 assembly3/reads/ERR1557082_1_filt.fastq.gz \
  -2 assembly3/reads/ERR1557082_2_filt.fastq.gz \
  -l ../shared/data/p3/FASTQ_filt/VREN1631_merged_keep90_min1k.fastq \
  -t 2 -o assembly3/VREN1631_unicycler
```

| Argument | Meaning |
|---|---|
| `-1`, `-2` | Supply the two mates of one Illumina library. |
| `-l` | Supply the long reads from the same isolate. |
| `-t 2` | Use two threads. |
| `-o` | Save the hybrid assembly in its own output folder. |

### 4.2 Copy and inspect your assigned FASTA

Use **Terminal 1**. You’ll now work with the **complete hybrid assembly** listed in your row of the class sheet. It comes from the same isolate as your assigned Illumina pair.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

Find the filename from the **Hybrid assembly FASTA filename** column in the shared folder.

```bash
ls ../shared/data/p3/prepared_assemblies
```

Create one folder for the three FASTAs you’ll compare.

```bash
mkdir -p assembly3/assemblies
```

Copy both Shovill assemblies. On the course site, click **Default** beside **Illumina run** and run the command below for Carlos’s assembly. Then enter **your own run ID** and copy the updated command. In the downloaded guide, replace the run ID in both places for the second copy. This gives each copy of `contigs.fa` a name you can recognise in the reports.

```bash
cp assembly3/ERR1557082_shovill/contigs.fa assembly3/assemblies/ERR1557082_Shovill.fasta
```

Next, copy your assigned complete assembly into the same folder. Set **Hybrid assembly (FASTA)** to the filename from your row. In the downloaded guide, replace `VREN1631_Flye.fasta` with that filename. Carlos’s example uses long reads alone.

```bash
cp ../shared/data/p3/prepared_assemblies/VREN1631_Flye.fasta assembly3/assemblies/
```

Look at the first few headers of the complete assembly you just copied. Use its filename here too.

```bash
grep -m 3 '^>' assembly3/assemblies/VREN1631_Flye.fasta
```

How many sequences does each FASTA contain? The command below counts the headers in each file. Check that you can identify your Shovill assembly, Carlos’s Shovill assembly and your assigned hybrid assembly in the output.

```bash
grep -c '^>' assembly3/assemblies/*.fasta
```

## Evaluate the assemblies with QUAST

### 5.1 Generate the report

QUAST accepts several FASTA files in one run and places their measurements in adjacent columns. Return to your VM work folder and check the path.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

If `onebag-assembly` is already active, go straight to the version check. Otherwise activate it first.

```bash
conda activate onebag-assembly
```

```bash
quast.py --version
```

Run QUAST on the FASTAs in your comparison folder. The shell expands `*.fasta` to the filenames you just checked, so the same command works for everyone.

```bash
quast.py assembly3/assemblies/*.fasta \
  --min-contig 500 --threads 2 --output-dir ../results/assembly3/quast
```

| Argument | Meaning |
|---|---|
| `assembly3/assemblies/*.fasta` | Read each FASTA in the folder and label its report column with its name. |
| `--min-contig 500` | Use sequences of at least 500 bp for the main statistics. |
| `--threads 2` | Use up to two CPU threads. |
| `--output-dir` | Write the HTML and text reports to this folder. |

Read the results in your VM terminal.

```bash
cat ../results/assembly3/quast/report.tsv
```

Download the **whole `quast` folder** to your laptop using either method. Replace `casebe` with your own folder name.

**MobaXterm.** As in Practical 1, use the SFTP panel on the left. From your home directory, open `course/users/casebe/results/assembly3/` and drag the `quast` folder to your laptop.

**Terminal or PowerShell.** Open a local terminal on your laptop, outside SSH. Run `scp` in the folder where you want to save the report.

```bash
scp -r biouser3@bioroom.uv.es:course/users/casebe/results/assembly3/quast .
```

Open `quast/report.html` in your browser.

### 5.2 Read the results

Find the three assembly names at the top of your report. First compare the two Shovill drafts to see how the same method performed on two isolates. Then compare your draft with your hybrid assembly to see how the two methods describe the same isolate.

![QUAST report comparing the Shovill and Flye assemblies of VREN1631. The cumulative length plot shows one curve for each assembly.](<images/Captura de pantalla 2026-12-07 a las 11.51.20.png>)

*Figure 4. Carlos’s report shows two assemblies of VREN1631. QUAST counts 195 contigs of at least 500 bp in his Shovill draft and 3 in his Flye assembly. Each curve adds the contig lengths from longest to shortest. Your report will have three columns, one for each FASTA in your folder.*

The table below explains some of the most widely used measures of assembly quality. Read the contig count and total length at the same 500 bp threshold for all three assemblies.

| Row in QUAST | What it measures |
|---|---|
| **# contigs** | Number of contigs that meet the threshold. The separate **# contigs (≥ 0 bp)** row includes all records. |
| **Total length** | Sum of the lengths of the contigs that meet the threshold, in bp. |
| **Largest contig** | Length of the longest contig, in bp. |
| **N50** | Starting with the longest contig and adding lengths, the length of the contig that brings the running total to at least 50% of the assembly length assessed. |
| **L50** | Number of contigs needed to reach that same point. |
| **GC (%)** | Percentage of G and C among the A, C, G and T bases in the contigs assessed. |

![Contigs sorted by length. The first four together cover at least half the total length.](images/GA7.png)

*Figure 5. The first four contigs span 53 of the 100 bp shown. The fourth contig is 8 bp long, so N50 is 8 bp and L50 is 4.* [Original N50 illustration](https://github.com/WCSCourses/AMR_2026/blob/f69e39b100fc73b813e644e7ec1e29c9008aa1cb/course_modules_2026/GA7.png)

Record the six measurements for **your Shovill** and **your hybrid assembly** in the corresponding columns of your class row. Carlos’s draft is the shared comparison in the report. For your isolate, how do N50 and L50 differ between the Shovill draft and the published assembly? [QUAST manual](https://quast.sourceforge.net/docs/manual.html)

## Check completeness and contamination

QUAST describes how the genome is distributed across contigs. BUSCO and CheckM2 give another view of quality by estimating how much expected genome content is present. Use the same three FASTAs for both tools. The BUSCO marker set and the CheckM2 database are available in the shared folder on the VM.

### 6.1 Look for conserved genes with BUSCO

BUSCO searches for conserved genes expected in a chosen lineage. It can assess draft and complete assemblies. Here we use the same bacterial marker set for all three assemblies. In your **VM terminal**, return to your work folder, activate BUSCO and check its version.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

```bash
conda activate onebag-busco
```

```bash
busco --version
```

Give BUSCO the comparison folder from section 4.2. It will assess each FASTA separately and write one summary row per assembly.

```bash
busco -i assembly3/assemblies -m genome -l bacteria_odb12.2 \
  --offline --download_path ../shared/data/p3/databases/busco \
  -c 2 --out_path ../results/assembly3 -o busco
```

| Argument | Meaning |
|---|---|
| `-i`, `-m genome` | Assess each FASTA in the input folder in genome mode. |
| `-l bacteria_odb12.2` | Select the bacterial marker set. |
| `--offline`, `--download_path` | Use the shared lineage already prepared on the server. |
| `-c 2` | Use two CPU threads. |
| `--out_path`, `-o` | Create the named analysis folder under your results directory. |

BUSCO takes several minutes to assess the three assemblies. When the shell prompt returns, open the batch summary and find the **Complete** percentage for each file.

```bash
cat ../results/assembly3/busco/batch_summary.txt
```

Example output for the two VREN1631 assemblies

```text
Input_file                Dataset           Complete  Single  Duplicated  Fragmented  Missing  n_markers  Translation table  Scaffold N50  Contigs N50  Percent gaps  Number of scaffolds
VREN1631_Flye.fasta       bacteria_odb12.2  98.3      96.6    1.7         1.7         0.0      116        11                 2925440       2925440      0.000%        3
ERR1557082_Shovill.fasta  bacteria_odb12.2  98.3      96.6    1.7         1.7         0.0      116        11                 40799         40799        0.000%        388
```

In Carlos’s example, BUSCO found **114 of 116 marker groups complete (98.3%)** in each assembly. Of the 116 groups, 112 were complete in a single copy and two were complete and duplicated. The remaining two were fragmented. Both assemblies therefore recovered the same proportion of complete markers, even though their contig counts differ. Enter the **Complete** percentage for each of your own FASTAs in the class sheet. [BUSCO user guide](https://busco.ezlab.org/busco_userguide.html)

### 6.2 Estimate genome quality with CheckM2

CheckM2 estimates completeness and contamination for each assembly in the same folder. Return to your personal VM work folder, activate CheckM2 and check its version.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

```bash
conda activate onebag-checkm2
```

```bash
checkm2 --version
```

Confirm that the shared reference database is available.

```bash
ls -lh ../shared/data/p3/databases/checkm2/CheckM2_database/uniref100.KO.1.dmnd
```

```bash
checkm2 predict --input assembly3/assemblies -x fasta \
  --database_path ../shared/data/p3/databases/checkm2/CheckM2_database/uniref100.KO.1.dmnd \
  --threads 2 --lowmem --output-directory ../results/assembly3/checkm2
```

| Argument | Meaning |
|---|---|
| `predict --input`, `-x fasta` | Read files ending in `.fasta` from the specified folder, one genome per file. |
| `--database_path` | Select the course copy of the CheckM2 database. |
| `--threads 2`, `--lowmem` | Use two threads and reduce memory use during the database search. |
| `--output-directory` | Write this run’s predictions and working files here. |

Allow a few minutes for CheckM2. While it runs, you can fill in the QUAST measurements in the class sheet. When the shell prompt returns, display the first three columns of the report.

```bash
cut -f 1-3 ../results/assembly3/checkm2/quality_report.tsv
```

Carlos’s output for VREN1631 is shown below.

```text
Name               Completeness  Contamination
ERR1557082_Shovill 100.0         1.56
VREN1631_Flye      100.0         1.66
```

CheckM2 estimates completeness and contamination independently. A completeness estimate of 100% can therefore appear alongside a small contamination estimate. Enter both percentages from your own report in the matching columns. [CheckM2 documentation](https://github.com/chklovski/CheckM2)

<a name="optional-species-check-with-sylph"></a>

## Species check with sylph (optional)

[Skip to the review](#review-your-assembly)

Use your **assigned filtered Illumina R1 and R2** for this optional check. Sylph compares the reads with a database of reference genomes. Use the species name and sequence identity of the most abundant reported match to check your sample label.

Return to your VM work folder and check the path.

```bash
cd ~/course/users/casebe/work
```

```bash
pwd
```

Activate the environment and check the version. In the commands below, replace Carlos’s run ID `ERR1557082` with the one from your row.

```bash
conda activate onebag-sylph
```

```bash
sylph --version
```

```bash
ls -lh ../shared/data/p3/databases/sylph/gtdb-r220-c1000-dbv1.syldb assembly3/reads/ERR1557082_1_filt.fastq.gz assembly3/reads/ERR1557082_2_filt.fastq.gz
```

Run one profile with both mates of your assigned sample.

```bash
sylph profile ../shared/data/p3/databases/sylph/gtdb-r220-c1000-dbv1.syldb \
  -c 1000 -1 assembly3/reads/ERR1557082_1_filt.fastq.gz -2 assembly3/reads/ERR1557082_2_filt.fastq.gz \
  -t 2 -o ../results/assembly3/sylph_reads.tsv
```

| Argument | Meaning |
|---|---|
| `profile` and the `.syldb` file | Compare a sample with the reference collection and report supported matches. |
| `-c 1000` | Match the sampling rate of the reference sketch. |
| `-1`, `-2` | Treat the two FASTQ mates as one sample. |
| `-t 2`, `-o` | Use two threads and write a tab-separated report. |

Show three columns from the report. They give the estimated taxonomic abundance (%), the adjusted average nucleotide identity (ANI, %) and the reference contig description, which includes the organism name for this database.

```bash
cut -f 3,5,15 ../results/assembly3/sylph_reads.tsv
```

Example output for VREN1631

```text
Taxonomic_abundance	Adjusted_ANI	Contig_name
100.0000	99.44	NZ_CP118955.1 Enterococcus faecium strain DSM 20477 chromosome, complete genome
```

For VREN1631 the description names *Enterococcus faecium* DSM 20477 and the adjusted ANI is **99.44%**. The taxonomic abundance is **100%** because this is the only reported match. The match supports the species recorded for the Illumina library. DSM 20477 is the strain name of the reference. If you run this optional check, enter the species name and adjusted ANI of the most abundant reported hit in the two **Illumina sylph** columns of your row. If sylph reports no hits, enter `No hit` and leave ANI blank. [sylph documentation](https://sylph-docs.github.io/sylph-cookbook/)

## Review your assembly

Check the names above the values you entered in your class row. The Shovill and hybrid columns should each contain the QUAST, BUSCO and CheckM2 results for that assembly of your assigned isolate.

When you finish, close the active course environment.

```bash
conda deactivate
```

### Credits

Teaching structure adapted from Fahad Khokhar’s [Wellcome Connecting Science AMR genome assembly practical](https://github.com/WCSCourses/AMR_2026/blob/main/course_modules_2026/genome_assembly/AMR_2026_Genome_assembly.md). The original course materials and this adaptation are available under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
