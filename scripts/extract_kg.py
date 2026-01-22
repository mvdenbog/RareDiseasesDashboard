from lxml import etree
import json

parser = etree.XMLParser(recover=True, huge_tree=True)
tree = etree.parse("data/raw/orphanet.xml", parser)
root = tree.getroot()

edges = []

# Iterate over all disorders
for d in root.xpath(".//DisorderList/Disorder"):
    orpha_id = d.findtext("OrphaCode").strip()

    # Disease → Gene associations
    for g_assoc in d.xpath(".//DisorderGeneAssociation"):
        gene_elem = g_assoc.find("Gene")
        if gene_elem is not None:
            gene_symbol = gene_elem.findtext("Symbol")
            gene_name = gene_elem.findtext("Name")
            # Optional: Ensembl ID if available
            ensembl = None
            for ext in gene_elem.xpath(".//ExternalReference"):
                if ext.findtext("Source") == "Ensembl":
                    ensembl = ext.findtext("Reference")
            edges.append({
                "src": orpha_id,
                "dst": gene_symbol,
                "gene_name": gene_name,
                "ensembl": ensembl,
                "rel": "ASSOCIATED_WITH"
            })

print(f"Extracted {len(edges)} disease-gene edges.")

with open("data/processed/kg_edges.json", "w") as f:
    json.dump(edges, f, indent=2)

