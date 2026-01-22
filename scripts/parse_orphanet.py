from lxml import etree
import json

parser = etree.XMLParser(recover=True, huge_tree=True)
tree = etree.parse("data/raw/orphanet.xml", parser)
root = tree.getroot()

out = []

for d in root.xpath(".//DisorderList/Disorder"):
    orpha = d.findtext("OrphaCode")
    name = d.findtext("Name")

    if orpha and name:
        out.append({
            "orpha_id": orpha.strip(),
            "name": name.strip()
        })

print(f"Parsed {len(out)} disorders")

with open("data/processed/orphanet.json", "w") as f:
    json.dump(out, f, indent=2)

