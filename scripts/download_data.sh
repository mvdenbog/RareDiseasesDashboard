#!/bin/bash
mkdir -p data/raw
curl -k -L -o data/raw/orphanet.xml http://www.orphadata.org/data/xml/en_product6.xml
curl -k -L -o data/raw/hp.obo https://purl.obolibrary.org/obo/hp.obo
