#!/usr/bin/env python
# addKEGGPathways.py

"""Function: Find KEGG Pathways from predicted proteins (alignPredicted.txt) from Module 09.

- Filter to only the BLAST output where evalue < 1e-50. (Blast was run 1e-10)
- Parse the Uniprot ID from each line of BLAST output, and get the related KEGG Orthology identifiers and pathways
- Append the KO ID, KEGG Pathway ID, and KEGG pathway description for each uniprot ID (from Swissprot DB)
- Skip PathIDs that start with 'path:map' but include a separate line for each 'path:ko' version 
    (repeat the BLAST data on each line)
"""

import argparse
import requests
import subprocess
import sys


def get_args():
    "Return parsed command-line arguments."

    parser = argparse.ArgumentParser(
        description="Finds the KEGG Pathways from previously-obtained alignPredicted.txt.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter)

    # Addresses the INPUT file location.
    parser.add_argument('infile',                               # name of the argument, we will later use args.infile to get this user input
                        metavar='INPUT File',                   # shorthand to represent the input value
                        help='Location of input file',          # message to the user, it goes into the help menu
                        type=str,                               # type of input expected, could also be int or float
                        default='../data/alignPredict.txt')     # default option if no input is given by the user
    
    # -e or --evalue --- define the e-Value threshold.
    parser.add_argument('-e', '--evalue',                       # name of the argument, we will later use args.evalue to get this user input
                        metavar='E-Value',                      # shorthand to represent the input value
                        help='E-Value of BLAST result',         # message to the user, it goes into the help menu
                        type=float,                             # type of input expected, could also be int or float 
                        default=1e-5,                           # default option if no input is given by the user
                        required=True)                          # whether this input must be given by the user, could also be True
    
    # -o or --output -- indicates the location of the output file for Pathways results.
    parser.add_argument('-o', '--outfile',
                        metavar='OUTPUT File',
                        help='Location of the output file',
                        type=str,
                        default='../results/KEGGPathways.txt',
                        required=True)

    return(parser.parse_args())


def getUniProtFromBlast(blast_line, evalue):
    # Return UniProt ID from the BLAST line of the evalue is below threshold, or False if evalue is above.
    blast_fields = blast_line.strip().split('\t')
    return blast_fields[1] if float(blast_fields[7]) < float(evalue) else False


def getKeggGenes(uniprotID):
    # Return a list of KEGG organism:gene pairs for a provided UniProtID.
    keggGenes = []
    result = requests.get(f'https://rest.kegg.jp/conv/genes/uniprot:{uniprotID}')
    for entry in result.iter_lines():
        try:
            keggGenes.append(entry.decode(result.encoding).split('\t')[1])
        except IndexError:
            pass
    return keggGenes


def loadKeggPathways():
    # Return dictionary of pathID=pathway_name from http://rest.kegg.jp/list/pathway/ko
    # Example: keggPathways['path:ko00564'] = 'Glycerophospholipid metabolism'
    keggPathways = {}
    result = requests.get('https://rest.kegg.jp/list/pathway/ko')
    for entry in result.iter_lines():
        name, *fields = entry.decode(result.encoding).split('\t')
        keggPathways[name] = fields[0]
    return keggPathways


def getKeggOrthology(kegg_id):
    # Return a list of KO ID (e.g. ko:K01108) for a provided KEGG ID (e.g.: 'hsa:4534').
    koGenes = []
    result = requests.get(f'https://rest.kegg.jp/link/ko/{kegg_id}')
    for entry in result.iter_lines():
        try:
            koGenes += [entry.decode(result.encoding).split('\t')[1]]
        except IndexError:
            pass
    return koGenes


def getKeggPathIDs(ko_ID):
    # Return the KEGG Path IDs (path:ko01100, etc.) for a provided KO ID (ko:K01108, etc)
    keggPaths = []
    result = requests.get(f'https://rest.kegg.jp/link/pathway/{ko_ID}')
    for entry in result.iter_lines():
        try:
            _, path = entry.decode(result.encoding).split('\t')
            keggPaths += [path]
        except ValueError:
            pass
    return keggPaths


def addKEGGPathways(infile, evalue, outfile):
    # Create /results directory. If the output file exists, delete it to start fresh.
    _ = subprocess.run("mkdir -p ../results/ | rm -f {outfile} | touch {outfile}",shell=True)

    sys.stdout.write("Loading full list of KEGG pathways from http://rest.kegg.jp/list/pathway/ko to a dictionary.\n")
    keggPathways = loadKeggPathways()

    sys.stdout.write(f"Establishing output file: {outfile}\n")
    # open(outfile, '+a') to APPEND to the file without overwriting it
    output = open(outfile, "+a")

    sys.stdout.write(f"Opening and reading from input file: {infile}\n")
    # To update progress bar - find how many total lines are in the input file.
    with open(infile, "r") as f:
        count_lines = sum(1 for line in f)
        current_line = 0
        sys.stdout.write(f'Reading lines in {infile}. Number of lines {count_lines}.\n\n')

    # Read input file one line at a time. Pipeline begins here.
    with open(infile, 'r') as file_in:
        for line in file_in.readlines():
            line = line.strip()
            current_line += 1
            # Displays progress bar in the terminal.
            _prog = current_line / count_lines
            sys.stdout.write(f"\rProgress: [{'#'*int(_prog * 50):50}] {_prog*100:.2f}%",)
            # Get Uniprot ID from the line, and begin pathway to find KEGG Pathways.
            uniProt = getUniProtFromBlast(line, evalue)
            if not uniProt: continue
            for kegg_id in getKeggGenes(uniProt):            # Convert Uniprot ID to KEGG ID.
                for ko_id in getKeggOrthology(kegg_id):      # Convert KEGG ID to KEGG Orthology ID.
                    for keggPath in getKeggPathIDs(ko_id):   # Obtain the KEGG Path ID from the KO ID.
                        if keggPath.startswith('path:map'): continue
                        keggP = keggPath.split(':')[1]
                        output.write(f"{line}\t{ko_id}\t{keggPath}\t{keggPathways[keggP]}\n")
    file_in.close()
    output.close()
    sys.stdout.write("\tCompleted.\n")


if __name__ == "__main__":
    args = get_args()
    addKEGGPathways(args.infile, args.evalue, args.outfile)
    sys.stdout.write(f"\nKEGG Pathway compilation written to {args.outfile}.\n\n")
