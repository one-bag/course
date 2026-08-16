# Glossary

The words the four days use, in the sense they use them. Keep this open in a
second tab.

## Sequencing and reads

**Read**
:   One sequence produced by a sequencer, from a few dozen bases to hundreds of
    thousands, depending on the instrument.

**FASTQ**
:   A read plus a quality score for every base of it. The format everything on
    day 1 starts from.

**Phred score**
:   The quality of a base call, on a log scale. Q20 is one wrong base in a
    hundred, Q30 is one in a thousand.

**Coverage or depth**
:   How many reads cover a given position. Thirty times coverage means the
    average base was read thirty times.

**Adapter**
:   Sequence added in the lab so the instrument can read the fragment. It is not
    part of the genome and is trimmed off.

## Assembly

**De novo assembly**
:   Reconstructing a genome from reads alone, without a reference.

**Contig**
:   A contiguous stretch of assembled sequence. An assembly is usually a set of
    them rather than one closed chromosome.

**Scaffold**
:   Contigs ordered and oriented relative to one another, with the gaps between
    them estimated.

**N50**
:   The length such that half the assembly sits in contigs at least that long.
    Useful, and easy to make look good without improving anything.

**Completeness and contamination**
:   Estimates of how much of the expected genome is present, and how much of
    something else is. Reported by CheckM2 and BUSCO.

## Variants and comparison

**SNP**
:   A single nucleotide difference between a sample and a reference, or between
    two samples.

**Reference-based**
:   Any analysis that maps reads or genomes onto one chosen genome. Fast, and
    blind to anything the reference does not contain.

**Core genome**
:   The part of the genome present in all, or almost all, members of a
    collection.

**Accessory genome**
:   Everything else: genes present in some members and not others.

**Pan-genome**
:   Core plus accessory, the full set of genes seen across the collection.

**Recombination**
:   Sequence acquired from elsewhere rather than inherited. It breaks the
    assumption a tree is built on, which is why it is usually removed first.

## Typing and resistance

**MLST**
:   Multi-locus sequence typing. An isolate's alleles at a handful of
    housekeeping genes, reduced to a sequence type.

**cgMLST**
:   The same idea over the whole core genome, hundreds or thousands of loci
    instead of seven.

**AMR**
:   Antimicrobial resistance. In this course, resistance determinants found in a
    genome rather than measured in a laboratory.

**Plasmid**
:   DNA that replicates independently of the chromosome and can move between
    cells. Where a resistance gene sits changes what it means.

**Replicon**
:   A unit of DNA that replicates on its own. Plasmid typing works by
    identifying them.

## Phylogenetics

**Phylogeny**
:   A hypothesis about how a set of sequences are related by descent, drawn as a
    tree.

**Branch length**
:   How much change happened along that branch, in the units of the model, not
    time, unless the tree says otherwise.

**Bootstrap support**
:   How often a given grouping appears when the data are resampled. High support
    means the data are consistent about it, not that it is true.

**Substitution model**
:   The assumptions about how sequences change, which the tree building method
    uses to weigh the evidence.

## One Health

**One Health**
:   Treating human, animal and environmental health as one problem, because the
    organisms move between them and so does the resistance they carry.

**Surveillance**
:   Watching a population over time, rather than answering one question once.
    The reason most of this course is about making results comparable.
