#!/usr/bin/env bash
# getPathDesc.sh
# Get KEGG pathway descriptions for all KO pathways.

curl https://rest.kegg.jp/list/pathway/ko 1>ko 2>ko.err