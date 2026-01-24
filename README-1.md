
# Phenotype-to-Gene Prioritization Pipeline 🧬

This repository contains a lightweight, reproducible pipeline to go from **free-text clinical phenotypes** to **ranked candidate genes**, using the Human Phenotype Ontology (HPO) and optional disease knowledge bases (e.g. Orphanet).  
It was initially developed in a hackathon context, with a strong emphasis on transparency, modularity, and explainability.

---

## 🔍 Overview

The workflow implements the following steps:

1. **Phenotype normalization**
   - Parse and normalize clinical phenotype descriptions
   - Map them to valid HPO terms (HP:XXXXXXX)

2. **HPO graph parsing**
   - Load and parse the HPO ontology (`hp.obo`)
   - Extract term relationships and metadata

3. **Phenotype → Gene association**
   - Match HPO terms to genes using curated HPO annotations
   - Aggregate and rank candidate genes based on phenotype overlap

4. **(Optional) Disease-aware enrichment**
   - Integrate disease–phenotype associations (e.g. Orphanet)
   - Propagate evidence from phenotypes → diseases → genes

---

## 📁 Repository Structure

```text
.
├── data/
│   ├── raw/
│   │   ├── hp.obo
│   │   └── orphanet/
│   └── processed/
├── parse_hpo.py
├── phenotypes_to_genes.py
├── extract_orphanet_phenotypes.py
├── extract_orphanet_genes.py
├── README.md
└── requirements.txt
```

---

## 🚀 Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/your-org/phenotype-to-gene.git
cd phenotype-to-gene
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Prepare data

Download the following resources and place them in `data/raw/`:

- **HPO ontology** (`hp.obo`)
- **HPO gene annotations** (`phenotype.hpoa`)
- **Orphanet files** (optional, XML or TSV)

---

## 🧠 Usage

### Parse HPO ontology

```bash
python parse_hpo.py
```

Builds an internal representation of HPO terms and relationships.

---

### Map phenotypes to candidate genes

```bash
python phenotypes_to_genes.py --phenotypes phenotypes.txt
```

Output:
- List of matched HPO terms
- Ranked candidate genes with supporting evidence

---

### Extract Orphanet phenotype associations (Option B)

```bash
python extract_orphanet_phenotypes.py
```

Produces:
- HPO–disease edges
- Clean, graph-ready associations

Followed by:

```bash
python extract_orphanet_genes.py
```

Which links:
- Disease → Gene
- Phenotype → Disease → Gene

---

## 📊 Output

Typical outputs include:

- `matched_hpo_terms.tsv`
- `candidate_genes_ranked.tsv`
- `hpo_disease_edges.tsv`
- `disease_gene_edges.tsv`

All outputs are designed to be:
- Human-readable
- Easily loadable into NetworkX / Neo4j / Cytoscape

---

## 🧩 Design Choices

- **No black box ML**: prioritization is rule-based and explainable
- **Ontology-first**: HPO is treated as a graph, not a flat list
- **Modular scripts**: each step can be swapped or extended
- **Hackathon-friendly**: fast to run, minimal setup

---

## 🛠️ Requirements

- Python ≥ 3.9
- Typical libraries:
  - `pandas`
  - `networkx`
  - `tqdm`
  - `obonet`

See `requirements.txt` for details.

---

## 🧪 Limitations

- Ranking strategy is intentionally simple
- No frequency weighting (yet)
- No negative phenotype handling
- Orphanet integration depends on data completeness

These are conscious trade-offs for clarity and speed.

---

## 🔮 Possible Extensions

- Add phenotype frequency weighting
- Integrate ClinVar / OMIM
- Add semantic similarity scoring
- Plug in ML-based re-ranking
- Export to knowledge graph databases

---

## 👤 Author

Developed by **Mathias Vandenbogaert**  
Bioinformatics · Omics · Knowledge graphs

---

## 📄 License

MIT License. See `LICENSE` for details.
