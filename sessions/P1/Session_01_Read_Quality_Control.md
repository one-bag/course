# Practical 1: Raw read quality control and processing

**Instructors:** Carlos Serna and Victor Lorente

## Table of Contents

1. [Introduction](#introduction)
2. [Illumina: examine the original reads](#illumina-examine-the-original-reads)
   - [2.1 Open your folder and copy your reads](#21-open-your-folder-and-copy-your-reads)
   - [2.2 Check the files and look at one read](#22-check-the-files-and-look-at-one-read)
   - [2.3 Run FastQC](#23-run-fastqc)
   - [2.4 Check the output](#24-check-the-output)
   - [2.5 Open the FastQC reports in your browser](#25-open-the-fastqc-reports-in-your-browser)
3. [Compare samples with MultiQC](#compare-samples-with-multiqc)
4. [Trim and filter the Illumina reads](#trim-and-filter-the-illumina-reads)
   - [4.1 Run fastp and check what was kept](#41-run-fastp-and-check-what-was-kept)
   - [4.2 Check the processed reads with FastQC](#42-check-the-processed-reads-with-fastqc)
5. [Explore and filter Oxford Nanopore reads](#explore-and-filter-oxford-nanopore-reads)
   - [5.1 Examine long reads with NanoPlot](#51-examine-long-reads-with-nanoplot)
   - [5.2 Trim adapter sequences with Porechop](#52-trim-adapter-sequences-with-porechop)
   - [5.3 Filter whole reads with Filtlong](#53-filter-whole-reads-with-filtlong)
   - [5.4 Check the filtered reads](#54-check-the-filtered-reads)
6. [Review your results](#review-your-results)
   - [6.1 Optional exercise with your Practical 3 reads](#61-optional-exercise-with-your-practical-3-reads)

## Introduction

Imagine the sequencing lab has just sent you the files for a bacterial isolate. Before using them to study its genome, you want to know two things. How much sequence did you get? And how confident can you be in the bases the sequencer reported? These are the questions behind **quality control (QC)**.

The lab prepares fragments of DNA for sequencing. Each time the sequencer reads a stretch of DNA, its software reports a sequence of bases called a **read** and assigns a **quality score** to each base call. A **FASTQ** file stores the identifier, sequence and quality scores for each read. The `.gz` ending means the file is compressed, but our tools can read it directly.

We’ll start with Illumina short reads from the **TB panel**. In **single-end** sequencing, the instrument reads each DNA fragment from one end, so all the reads go into one FASTQ file. In **paired-end** sequencing, it reads both ends of each fragment and saves the two reads in separate files, **R1** and **R2**. Both files follow the same fragment order, so the first read in R1 pairs with the first read in R2, and so on. For 100 fragments, you get 100 reads in a single-end run or 100 pairs (200 reads in total) in a paired-end run.

In section 5, everyone will switch to long reads from an *Enterococcus faecium* isolate sequenced with **Oxford Nanopore (ONT)**. Long reads can differ greatly in length, so we’ll look at how much sequence they contribute as well as how many reads we have.

## Illumina: examine the original reads

Find your name in the class sheet. The **Read layout** column tells you whether your TB reads are **single-end** or **paired-end**. Follow the matching example and use your own FASTQ filenames. After each step, both groups use the same reports and questions. For single-end data, enter your measurements in **R1 / single-end** and leave the R2 cells empty.

<a href="https://docs.google.com/spreadsheets/d/1xKomLbSfIX74CS-pohMn5CcqWVINteTHGELDk5o9uCw/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Open the class sheet for FASTQ assignments and QC results</a>.

### 2.1 Open your folder and copy your reads

Log in to the course VM using the SSH command in the server guide. Everyone uses the same server account, `biouser3`, and has a personal folder. Carlos’s folder is `casebe`. Replace `casebe` with the folder name assigned to you throughout this practical.

In the **VM terminal**, go to your personal data folder.

```bash
cd ~/course/users/casebe/data
```

Check which folder you are in.

```bash
pwd
```

The path should end in your folder name followed by `/data`. In the commands below, `..` means one folder up from here. The path `../shared/data` leads to the class datasets, `../work` holds your processed FASTQs, and `../results` holds your reports.

Copy the original TB FASTQ files listed in your row. The final dot means “copy here”. The `-n` option keeps an existing copy if you run the command again.

**Paired-end example.** Sample N0054 has two FASTQs from run `ERR2704678`. Copy your R1 file.

```bash
cp -n ../shared/data/p1/FASTQ_raw/TB/ERR2704678_1.fastq.gz .
```

Copy its partner, R2.

```bash
cp -n ../shared/data/p1/FASTQ_raw/TB/ERR2704678_2.fastq.gz .
```

**Single-end example.** Sample P003 has one FASTQ from run `ERR464723`. Copy your single file.

```bash
cp -n ../shared/data/p1/FASTQ_raw/TB/ERR464723.fastq.gz .
```

Activate the course software.

```bash
conda activate onebag-qc
```

We’ll use `qc1` to keep the files from **Practical 1** together. From your `data` folder, create `../work/qc1` for the FASTQ files you produce and `../results/qc1` for the reports you’ll download. Your original reads stay here in `data`.

```bash
mkdir -p ../work/qc1 ../results/qc1
```

### 2.2 Check the files and look at one read

```bash
ls -lh
```

Check the names against your row. For N0054 you should find `ERR2704678_1.fastq.gz` and `ERR2704678_2.fastq.gz`. For P003 you should find `ERR464723.fastq.gz`. Read one record from R1 if you have paired-end reads, or from your single FASTQ if you have single-end reads.

**Paired-end** (R1)

```bash
seqkit head -n 1 ERR2704678_1.fastq.gz
```

**Single-end**

```bash
seqkit head -n 1 ERR464723.fastq.gz
```

Here is the first record for P003. Your run will have its own identifiers, bases and quality scores.

```text
@ERR464723.1 HWI-ST1363:111:D1GE8ACXX:6:1101:1571:2181/1
GTAGGAGGTCACCGGCCGGCTGACCGGGTCGCTGGACAGCGGGCGTCCGTC
+
@?@FFFFFDFHDHIIBIGG@FGBAH:FH6AHGFHH2??B2>BDBBD98B<B
```

Read the four lines from top to bottom. The header starts with `@` and identifies the read. The second line gives its sequence. The `+` on the third line separates the sequence from the quality scores. Each character on the fourth line describes the base at the same position on the second line.

In P003, the first base is `G` and the character directly beneath it on the quality line is `@`. What are they in your record? We have looked at one read. Now let’s look at all of them.

### 2.3 Run FastQC

FastQC examines all the reads in a file and creates a visual report. One plot shows whether base calls become less reliable towards the end of the reads. For a paired-end library, you can compare that plot across the two mates. First, make a folder for the reports. [FastQC](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/)

```bash
mkdir -p ../results/qc1/raw_qc
```

**Paired-end.** Give FastQC both filenames. With two threads it can check the files at the same time and write one report for each.

```bash
fastqc --threads 2 --outdir ../results/qc1/raw_qc ERR2704678_1.fastq.gz ERR2704678_2.fastq.gz
```

**Single-end.** Give FastQC your one filename. One thread is enough for one file.

```bash
fastqc --threads 1 --outdir ../results/qc1/raw_qc ERR464723.fastq.gz
```

### 2.4 Check the output

```bash
ls ../results/qc1/raw_qc
```

FastQC writes an HTML report and a ZIP file for each input. Check that you can see both files for each FASTQ you analysed.

**Paired-end example**

```text
ERR2704678_1_fastqc.html    ERR2704678_1_fastqc.zip
ERR2704678_2_fastqc.html    ERR2704678_2_fastqc.zip
```

**Single-end example**

```text
ERR464723_fastqc.html       ERR464723_fastqc.zip
```

### 2.5 Open the FastQC reports in your browser

The reports are on the VM. To open them in your browser, copy them to your laptop. Leave your VM session open.

**Using Terminal or PowerShell.** Open a **second terminal on your laptop** in the folder where you want the download. Run the command from the server guide. Keep `biouser3@bioroom.uv.es` as shown and replace only `casebe` with your assigned folder name.

```bash
scp -r biouser3@bioroom.uv.es:course/users/casebe/results .
```

The `-r` copies the `results` folder and its contents. The final dot means “into this folder on my laptop”. You can run the same command here again after each analysis to download the new reports.

**Using FileZilla or WinSCP.** Connect by SFTP with the settings in the server guide. On the server side, open `course/users/casebe` (using your own folder name) and download the `results` folder.

On your laptop, open `results/qc1/raw_qc`. Double-click the HTML report for your single-end file or R1. If you have an R2 report, open it in a second browser tab.

The menu on the left lists the checks. FastQC marks each one **green** (pass), **amber** (warning) or **red** (fail). Use the screenshots from N0054 R1 to find the same panels in your own report.

#### Basic statistics

Open **Basic Statistics** to find the number of reads (**Total Sequences**), the total number of bases, the read length or length range, and the percentage of G and C bases (**%GC**).

![Example FastQC Basic Statistics table showing Total Sequences, Sequence length and %GC.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.44.39.png)

You can also use SeqKit to check read counts, total bases and read lengths in the terminal. From your personal `data` folder, run the command for your reads.

**Paired-end**

```bash
seqkit stats --threads 1 ERR2704678_1.fastq.gz ERR2704678_2.fastq.gz
```

**Single-end**

```bash
seqkit stats --threads 1 ERR464723.fastq.gz
```

#### Where does quality change?

Open **Per base sequence quality**. The horizontal axis follows the read from its first base to its last. The vertical axis gives the Phred quality score. Q20 corresponds to an estimated error probability of 1 in 100 for a base call, and Q30 to 1 in 1,000. The red line shows the median, the box the middle half of the scores and the blue line the mean. Compare the first and last positions in your report. If you have two reports, check whether quality falls earlier in one mate.

![FastQC box plots showing the distribution of quality scores at successive read positions.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.47.18.png)

Now open **Per sequence quality scores**. Each read contributes one mean score to this distribution. A peak on the right means many reads have high average quality. Do you see a second group towards the left?

![FastQC distribution of mean quality scores across whole reads.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.47.46.png)

#### What else can you see in the reports?

Choose one feature you can see in your own reports. Note the filename, the panel and a value or read position. You’ll return to the same feature after trimming.

**Per base sequence content.** The four lines show the percentage of A, C, G and T at each position. In these TB samples, G and C are more abundant than A and T. Look for changes in those proportions as you move along the read.

**P003 (single-end), pass.** The proportions stay fairly steady from the start. G and C track close together, as do A and T.

![P003 passes the FastQC per base sequence content check. Each base stays at a similar percentage across the read.](images/ERR464723_per_base_sequence_content.png)

**N0054 (R1), fail.** The proportions change sharply over the first ten bases and then settle. FastQC flags this early bias. Where do the lines settle in your own sample?

![N0054 R1 fails the FastQC per base sequence content check. The four lines fluctuate near the start and then level off.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.48.22.png)

**Per sequence GC content.** Each read has its own GC percentage. The red line shows how these values are distributed. The blue curve shows the expected distribution based on the most common GC percentage in the file. Does your red curve follow it, or can you see a shoulder or a second peak?

![FastQC distribution of GC percentages per read.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.48.39.png)

**Per base N content.** An N means the software could not confidently call a base. Where along the read do Ns appear? Check the vertical scale before judging the size of the effect.

![FastQC percentage of reads with an N at each position.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.49.01.png)

**Sequence duplication levels.** Some sequences occur more than once. Sampling the same sequence and amplifying DNA during library preparation can both contribute. How common are repeated sequences in your sample?

![FastQC plot showing how often sequences recur.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.49.19.png)

**Adapter content.** If the instrument reads past the end of a DNA fragment, it can read into an adapter added during library preparation. Each line shows the percentage of reads in which FastQC has detected that adapter by a given position. If a line rises towards the end, check the vertical scale. What percentage of reads does it reach?

![FastQC Adapter Content plot showing cumulative adapter detection along the reads.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%209.49.42.png)

For more detail on each plot and how FastQC assigns a pass, warning or fail, see the [official FastQC guide to the analysis modules](https://www.bioinformatics.babraham.ac.uk/projects/fastqc/Help/3%20Analysis%20Modules/).

## Compare samples with MultiQC

FastQC gives you one report per file. **MultiQC** brings those results into a single interactive report so you can compare samples. The class report contains the original reads from all 40 TB libraries. Each paired-end run contributes two files and each single-end run contributes one, giving 72 files in total. Download it from your **laptop terminal**.

```bash
scp biouser3@bioroom.uv.es:course/shared/data/p1/results/demo/TB_raw_multiqc.html .
```

Open `TB_raw_multiqc.html` in your browser. In **General Statistics**, find your own run accession. For a paired-end run, look for the two rows ending in `_1` and `_2`. For a single-end run, look for one row named with the accession alone. Then find `SRR3647357_1` and `SRR3647359_1`. Which of these two R1 files has shorter reads on average? Compare **Avg len**, then open **Sequence Length Distribution** to see whether all reads in that run have the same length.

**Optional.** If you have two or more FastQC ZIP files from section 2.4, you can compare them in your own MultiQC report. For a paired-end run, these are the R1 and R2 reports. Run the command below from your personal `data` folder on the **VM**. If you have just one single-end report, you can go straight to section 4.

```bash
multiqc ../results/qc1/raw_qc -m fastqc --outdir ../results/qc1/multiqc --no-data-dir
```

You’ll find your report in `results/qc1/multiqc/multiqc_report.html`. Download it as in section 2.5.

## Trim and filter the Illumina reads

### 4.1 Run fastp and check what was kept

Return to the **VM terminal** and open your personal `data` folder again. Replace `casebe` with your folder name.

```bash
cd ~/course/users/casebe/data
```

Check that you can see the original TB FASTQ or pair listed in your row.

```bash
ls -lh
```

An adapter at the end of a read can often be removed while keeping the rest of the sequence. This is called **trimming**, and fastp can do the same for a low-quality tail. After trimming, fastp uses **filtering** to discard reads that are too short or have too many low-quality or undetermined bases. With single-end data, fastp checks each read independently. With paired-end data, it keeps a pair only when both mates pass. [fastp documentation](https://github.com/OpenGene/fastp)

First, create a folder for the fastp reports.

```bash
mkdir -p ../results/qc1/fastp
```

Run the command for your single-end or paired-end reads. Keep the original run name in each output and add `_filt` before `.fastq.gz`. Each block is one command.

**Paired-end.** Provide both mates in the same run so that the filtered files stay paired.

```bash
fastp --in1 ERR2704678_1.fastq.gz --in2 ERR2704678_2.fastq.gz \
  --out1 ../work/qc1/ERR2704678_1_filt.fastq.gz --out2 ../work/qc1/ERR2704678_2_filt.fastq.gz \
  --detect_adapter_for_pe --cut_tail --cut_window_size 4 --cut_mean_quality 20 \
  --length_required 40 --thread 2 \
  --html ../results/qc1/fastp/report.html --json ../results/qc1/fastp/report.json
```

**Single-end.** Provide one input and one output. fastp detects adapters in single-end data by default.

```bash
fastp --in1 ERR464723.fastq.gz --out1 ../work/qc1/ERR464723_filt.fastq.gz \
  --cut_tail --cut_window_size 4 --cut_mean_quality 20 \
  --length_required 40 --thread 2 \
  --html ../results/qc1/fastp/report.html --json ../results/qc1/fastp/report.json
```

| Option | What it does |
|---|---|
| `--in1`, `--in2` | Read R1 or the single-end FASTQ with `--in1`. Add R2 with `--in2` for a pair. |
| `--out1`, `--out2` | Write the filtered reads to one compressed FASTQ per input. |
| `--detect_adapter_for_pe` | Try to identify adapter sequences in paired-end data. fastp can also recognise adapter sequence where the mates overlap. |
| `--cut_tail` | Examine the read from its 3′ end and trim a low-quality tail. |
| `--cut_window_size 4`, `--cut_mean_quality 20` | Examine four bases at a time. Stop cutting when the window’s mean quality reaches Q20. |
| `--length_required 40` | Require each read to have at least 40 bases after trimming. For paired output, both mates must pass. |
| `--thread 2` | Use two worker threads on the course machine. |
| `--html`, `--json` | Save an HTML report for the exercise and a machine-readable copy for later analyses. |

When fastp finishes, look at the summary in your terminal. It reports the counts for your single file or for each mate before and after filtering. The **Filtering result** excerpt below comes from N0054. Which reason accounts for the most discarded reads in your sample? Near the end of the summary, fastp also prints the two report paths.

```text
Filtering result:
reads passed filter: 3369238
reads failed due to low quality: 75118
reads failed due to too many N: 2594
reads failed due to too short: 12824
reads with adapter trimmed: 370810
bases trimmed due to adapters: 16060722
```

Check the output filenames in your work folder.

```bash
ls -lh ../work/qc1
```

Find one `_filt.fastq.gz` file for a single-end run or two for a paired-end run. Locate the reports next.

```bash
ls ../results/qc1/fastp
```

To download the HTML report, run this command in a terminal on your **laptop**. Replace `casebe` with your own course folder name.

```bash
scp biouser3@bioroom.uv.es:course/users/casebe/results/qc1/fastp/report.html .
```

Open the downloaded `report.html` in your browser. The interactive plots need an internet connection.

In **Summary**, compare **Before filtering** and **After filtering**. For paired-end data, **total reads** includes both mates.

Back in your personal `data` folder on the **VM**, run the command below. It reads `report.json` and subtracts the number of bases left after filtering from the original total. The number it prints is **bases removed by fastp (bp)**, including trimmed ends and all bases in discarded reads.

```bash
python -c 'import json; s = json.load(open("../results/qc1/fastp/report.json"))["summary"]; print(s["before_filtering"]["total_bases"] - s["after_filtering"]["total_bases"])'
```

### 4.2 Check the processed reads with FastQC

From your personal `data` folder, make a separate folder for the reports on the filtered reads.

```bash
mkdir -p ../results/qc1/clean_qc
```

Run FastQC again using the `_filt.fastq.gz` files from section 4.1. Choose the command for single-end or paired-end reads.

**Paired-end**

```bash
fastqc --threads 2 --outdir ../results/qc1/clean_qc ../work/qc1/ERR2704678_1_filt.fastq.gz ../work/qc1/ERR2704678_2_filt.fastq.gz
```

**Single-end**

```bash
fastqc --threads 1 --outdir ../results/qc1/clean_qc ../work/qc1/ERR464723_filt.fastq.gz
```

Look for one new HTML report per filtered file.

```bash
ls ../results/qc1/clean_qc
```

Download the reports as in section 2.5. Open the raw report from `raw_qc` and its matching filtered report from `clean_qc` side by side. For P003 these are `ERR464723_fastqc.html` and `ERR464723_filt_fastqc.html`. If you have a pair, compare R1 with filtered R1, then R2 with filtered R2. Return to the feature you noted in section 2.5. What changed after processing, and how many bases did it cost?

## Explore and filter Oxford Nanopore reads

So far, you’ve checked the quality of Illumina short reads from the TB panel. You’ll now work with Oxford Nanopore long reads from a different bacterium, *Enterococcus faecium*. Tomorrow, you’ll work with this species again to assemble genomes and assess their quality. Your assigned Nanopore reads come from a study by [Arredondo-Alonso et al. (2020)](https://doi.org/10.1128/mBio.03284-19).

### 5.1 Examine long reads with NanoPlot

Find your file in the **Enterococcus ONT FASTQ filename** column of the class sheet. For this practical, copy it from `~/course/shared/data/p1/nanopore_inputs/` on the VM.

In the **VM terminal**, open your personal `data` folder. Replace `casebe` with your own course folder name.

```bash
cd ~/course/users/casebe/data
```

The commands use Carlos’s `VREN1631_merged.fastq.gz` as an example. Replace it with the exact filename from your row, such as `E7171_porechop.fastq.gz`. Copy your file once into `data`. You’ll examine this copy with NanoPlot and then use it as the input for Filtlong. If a copy already exists, `cp -i` asks before replacing it.

```bash
cp -i ../shared/data/p1/nanopore_inputs/VREN1631_merged.fastq.gz .
```

In the remaining commands, replace `VREN1631_merged` with the part of your assigned filename before `.fastq.gz`. Use that name for the input and both filtered outputs. Check your copy before starting NanoPlot.

```bash
ls -lh VREN1631_merged.fastq.gz
```

Like FastQC, **NanoPlot** gives you a visual overview of read quality. Nanopore reads vary widely in length, so NanoPlot is a better fit here. It shows how long the reads are, how much sequence they contribute and how quality varies with length. [NanoPlot documentation](https://github.com/wdecoster/NanoPlot#readme)

Create a folder for the report on your reads before Filtlong.

```bash
mkdir -p ../results/qc1/ont/before_filtlong
```

Run NanoPlot on your assigned FASTQ to generate the interactive HTML report. It may take a few minutes. Leave the VM terminal open and wait until the prompt returns before entering the next command.

```bash
NanoPlot --fastq VREN1631_merged.fastq.gz --threads 1 --no_static --only-report \
  --plots dot --outdir ../results/qc1/ont/before_filtlong
```

Find the report and the text summary, `NanoStats.txt`.

```bash
ls ../results/qc1/ont/before_filtlong
```

**To read the statistics in the VM terminal**, open `NanoStats.txt` from your personal `data` folder. The **General summary** gives the read count, total bases and read length N50. Below it you can see how many reads exceed each quality cutoff.

```bash
cat ../results/qc1/ont/before_filtlong/NanoStats.txt
```

Here are three lines from the VREN1631 summary.

```text
Number of reads:                953,561.0
Read length N50:                  6,082.0
Total bases:              2,501,085,935.0
```

**To explore the plots**, download the HTML report from a terminal on your **laptop**. Replace `casebe` with your course folder name.

```bash
scp biouser3@bioroom.uv.es:course/users/casebe/results/qc1/ont/before_filtlong/NanoPlot-report.html NanoPlot-before-filtlong.html
```

Open `NanoPlot-before-filtlong.html` in your browser and click a plot title to expand it. The interactive plots need an internet connection.

| What to look for | How to read it |
|---|---|
| Read count and yield | **Number of reads** counts FASTQ records. **Total bases** is their combined length, also called the yield. |
| Which read lengths are most common? | Open the **Non weighted histogram of read lengths**. Each bar counts the reads in one length range. |
| Which reads contribute most of the DNA sequence? | Open the **Weighted histogram of read lengths**. Each bar adds up the bases carried by reads in that range. |
| Quality scores | In **Read lengths vs Average read quality**, each dot represents a read. The histogram on the right shows the distribution of average quality scores for the reads displayed. The table above the plots gives the percentage of all reads above each quality cutoff. |

This weighted histogram comes from the original VREN1631 run. Use your own NanoPlot report to read the values for your assigned file.

![Weighted read-length histogram from the VREN1631 raw NanoPlot report. The vertical axis counts bases.](images/Captura%20de%20pantalla%202026-12-06%20a%20las%2015.39.24.png)

In the length-versus-quality plot, do reads of similar length always have similar quality? Keep this report for comparison after Filtlong.

### 5.2 Trim adapter sequences with Porechop

Adapters are short sequences attached to DNA during library preparation. Porechop recognises matching adapter sequences at read ends and trims them. The study authors trimmed the public FASTQs with Porechop 0.2.1 before depositing them. The teaching team trimmed the VREN1631 example separately. Your file is ready for Filtlong as soon as you have examined it with NanoPlot. [Porechop documentation](https://github.com/rrwick/Porechop)

Back in the **VM terminal**, go to your personal `data` folder to read the worked example.

```bash
cd ~/course/users/casebe/data
```

We’ve uploaded a summary from the VREN1631 run as an example of what Porechop reports. Open it and compare the number of reads loaded with the number written. A read trimmed at both ends appears in both trimming counts.

```bash
cat ../shared/data/p1/results/porechop/VREN1631_summary.txt
```

**Before Porechop.** The original VREN1631 file contained 981,430 reads.

![VREN1631 raw NanoPlot report showing read length on the horizontal axis and average read quality on the vertical axis.](images/Captura%20de%20pantalla%202026-12-06%20a%20las%2015.40.00.png)

**After Porechop.** The adapter-trimmed file contained 953,561 reads. This is the starting point for the VREN1631 Filtlong example.

![VREN1631 after Porechop and before Filtlong. Each dot shows the length and mean quality of one Nanopore read.](images/Captura%20de%20pantalla%202026-12-09%20a%20las%2011.02.36.png)

Each dot shows one read. Check the tick labels on both axes when comparing the plots because NanoPlot uses a different scale in each report.

**General usage only. Do not run Porechop in this practical.**

`porechop -i INPUT.fastq.gz -o TRIMMED.fastq.gz --threads 2 --no_split`

The `--no_split` option keeps internal adapter matches from splitting a read. Continue to section 5.3 with the FASTQ already in your `data` folder.

### 5.3 Filter whole reads with Filtlong

From your personal `data` folder, run Filtlong on the same assigned FASTQ you examined with NanoPlot in section 5.1. Filtlong ranks whole reads by length and base quality. With `--keep_percent 90`, it keeps the highest-scoring reads until they cover about **90% of the input bases**. For 100 million input bases, the target is about 90 million bases. The fraction of reads kept depends on their lengths. Each Filtlong run can take a few minutes. Wait until the VM prompt returns before starting the next command. [Filtlong documentation](https://github.com/rrwick/Filtlong)

```bash
filtlong --keep_percent 90 VREN1631_merged.fastq.gz > ../work/qc1/VREN1631_merged_keep90.fastq
```

The terminal shows how many bases Filtlong kept. The `>` writes the selected reads to a FASTQ. Check its name and size before using it as input for the next step.

```bash
ls -lh ../work/qc1/VREN1631_merged_keep90.fastq
```

Now keep only reads **at least 1,000 bp long**. A 950 bp read is discarded. A 1,500 bp read keeps all 1,500 bases.

```bash
filtlong --min_length 1000 ../work/qc1/VREN1631_merged_keep90.fastq > ../work/qc1/VREN1631_merged_keep90_min1k.fastq
```

### 5.4 Check the filtered reads

From your `data` folder on the VM, use SeqKit to measure both Filtlong outputs. This command saves the statistics in a tab-separated file. Wait for the prompt to return.

```bash
seqkit stats --basename --threads 1 --all --tabular \
  --out-file ../results/qc1/ont/filtlong_stats.tsv \
  ../work/qc1/VREN1631_merged_keep90.fastq ../work/qc1/VREN1631_merged_keep90_min1k.fastq
```

Now print the filename, read count, total bases, shortest read and read length N50. You should see one row for each FASTQ.

```bash
cut -f 1,4-6,13 ../results/qc1/ont/filtlong_stats.tsv
```

For the instructor’s VREN1631 example, the table reads as follows.

```text
file                                num_seqs  sum_len     min_len  N50
VREN1631_merged_keep90.fastq        369835    2250978431  2007     6153
VREN1631_merged_keep90_min1k.fastq  369835    2250978431  2007     6153
```

Compare `num_seqs` (number of reads), `sum_len` (total bases) and `min_len` (shortest read). Did the 1,000 bp cutoff remove any reads? The minimum length in the first row explains why. Record the read count after the 90% step and the final read count, total bases and N50 in your class row.

To see where you started, open the NanoPlot summary for your assigned FASTQ before Filtlong.

```bash
head -n 9 ../results/qc1/ont/before_filtlong/NanoStats.txt
```

Compare **Number of reads**, **Total bases** and **Read length N50** with the final values. To find the N50, sort the reads from longest to shortest and add their lengths until you reach half of all the bases. The length of the read that takes you to halfway is the N50. Did you retain the same fraction of reads as bases?

**Optional visual check.** To see how the length and quality distributions changed, repeat NanoPlot with the same settings on your final FASTQ. It creates the output folder for you.

```bash
NanoPlot --fastq ../work/qc1/VREN1631_merged_keep90_min1k.fastq --threads 1 --no_static --only-report \
  --plots dot --outdir ../results/qc1/ont/keep90_min1k
```

**Optional.** NanoPlot gives each read a mean quality score. **nanoQC** lets you look more closely at the ends. It plots average quality and the proportions of A, C, G and T at each position near the start and end of reads. Run it on your final FASTQ to see whether quality changes near either end. [nanoQC documentation](https://github.com/wdecoster/nanoQC#readme)

```bash
nanoQC -o ../results/qc1/ont/nanoqc_final ../work/qc1/VREN1631_merged_keep90_min1k.fastq
```

Download the reports from your **laptop terminal**, replacing `casebe` with your own folder. You can also use SFTP as in section 2.5.

```bash
scp -r biouser3@bioroom.uv.es:course/users/casebe/results/qc1/ont .
```

Inside the downloaded `ont` folder, open `before_filtlong/NanoPlot-report.html` and `keep90_min1k/NanoPlot-report.html` side by side to compare the same plots.

Open `nanoqc_final/nanoQC.html` and compare **Quality score from start** with **Quality score from end**. [The author’s guide to the read-end plots](https://gigabaseorgigabyte.wordpress.com/2017/06/15/per-base-sequence-content-and-quality-end-of-reads/)

## Review your results

Return to the feature you picked in your first FastQC report. What did you expect trimming to change? Show a neighbour the same panel before and after processing. Which part of the plot supports your interpretation?

Open the <a href="https://docs.google.com/spreadsheets/d/1xKomLbSfIX74CS-pohMn5CcqWVINteTHGELDk5o9uCw/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">class sheet</a> and finish your row with the QC results for your TB short reads and *E. faecium* long reads. If you had a single-end TB file, leave the R2 cells empty.

### 6.1 Optional exercise with your Practical 3 reads

If you finish early, try the Illumina QC workflow with the *Enterococcus faecium* isolate you’ll assemble in Practical 3. Find your R1 and R2 filenames in the <a href="https://docs.google.com/spreadsheets/d/1ZuWC61z_UA6x96hCbZiARBgGHX4nXh6wsIY-KS1wdeM/edit?gid=0#gid=0" target="_blank" rel="noopener noreferrer">Practical 3 class sheet</a>. The sheet lists the filtered files. Remove `_filt` from each filename to get the names of the raw reads.

Return to your personal `data` folder on the VM.

```bash
cd ~/course/users/casebe/data
```

Once the raw reads are available in the shared folder, copy your pair. The example uses Carlos’s run, `ERR1557082`. Replace it with the run ID from your row in both filenames.

```bash
cp -n ../shared/data/p1/FASTQ_raw/Enterococcus_faecium/ERR1557082_1.fastq.gz \
  ../shared/data/p1/FASTQ_raw/Enterococcus_faecium/ERR1557082_2.fastq.gz .
```

Give this exercise its own folders for filtered reads and reports.

```bash
mkdir -p ../work/qc1_enterococcus ../results/qc1_enterococcus
```

Repeat the **paired-end** steps in [section 2, starting with the FASTQ check](#22-check-the-files-and-look-at-one-read), and [section 4](#trim-and-filter-the-illumina-reads) with your new filenames. Use `qc1_enterococcus` wherever a command uses `qc1`, and download the reports into a separate folder on your laptop. You can also make a MultiQC report for this pair using the optional command in [section 3](#compare-samples-with-multiqc).

Everyone will receive the filtered R1 and R2 files at the start of Practical 3, whether or not you try this exercise.

When you have finished, leave the course environment.

```bash
conda deactivate
```

Close your SSH session.

```bash
exit
```

### Credits

Adapted from the [Wellcome Connecting Science AMR course practical](https://github.com/WCSCourses/AMR_2026/blob/main/course_modules_2026/Data_access_QC/Computational_Practical_2_Accessing_Data_and_Quality_Control.md). The original course materials and this adaptation are available under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
