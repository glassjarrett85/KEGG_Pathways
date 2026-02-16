# Finding KEGG Pathways from BLAST Output

## Overview

This assignment will parse through BLAST data from previously predicted proteins and generate KEGG Ortholog IDs and KEGG Pathways from Uniprot ID numbers.

1) Copy the alignPredicted.txt file from module09 into a local working directory.
2) Run the script addKEGGPathways.py using options as indicated below. This code contains a series of functions which will:
    a) Parse each line from the input file.
    
    b) Filter out lines with e-values below the provided threshold.
    
    c) From the Uniprot ID in each line, obtain the KEGG Protein ID number.
    
    d) Use KEGG Protein ID number to get the KEGG Orthology. (KO)
    
    e) With the KEGG Orthology, obtain KEGG Pathways.
    
    f) Append the parsed line, plus the KEGG ID, KO ID, KEGG Pathway name, and KEGG Pathway description to the output file.
    

## Author

Jarrett Glass

## Date created

15 Apr 2023

## Running this script

This script is a python file which was written to be run on a local machine.  The intended input file in this instance is the alignPredicted.txt file which was the output from Module09. Since this file contains over 640,000 lines of BLAST data, a shortened version was generated for the purposes of this assignment. From the Parent directory,

$ head -300 data/alignPredicted.txt >data/alignPredicted_short.txt

With this new input file, the script was run with syntax

$ python3 scripts/addKEGGPathways.py [input file] -e [e-value threshold] -o [output file]

Which meant in this case:

$ python3 scripts/addKEGGPathways.py data/alignPredicted_short.txt -e 1e-50 -o results/KEGGPathways.txt

The script was further tested using the provided pytest module, and all five tests passed.  A note on the test cases though - the first two tests had initially failed because instead of recognizing the items in the strings being separated by TABs, it instead recognized them as an uneven number of spaces. These were accounted for by replacing the spacing between each item with a '\t' to ensure they were tab-separated.

## Methodology

A file of BLAST output data from *de novo* transcriptome assembly of sea anenome *Aiptasia pallida* was obtained by previously described processes [1]. The BLAST data was filtered for e-values below 1e-50, and the KEGG database was accessed to retrieve KEGG Protein IDs, KEGG Orthologies, and orthology pathways [2], all of which were appended to an output file.

## Citations

1. Glass, J. (2023). Predicting Proteins Using TransDecoder and BLASTp. https://github.com/NU-Bioinformatics/module-09-glassjarrett/blob/master/README.md

2. Kanehisa, M., Furumichi, M., Sato, Y., Ishiguro-Watanabe, M., & Tanabe, M. (2021). KEGG: integrating viruses and cellular organisms. Nucleic Acids Research, 49(D1), D545–D551. https://doi.org/10.1093/nar/gkaa970
