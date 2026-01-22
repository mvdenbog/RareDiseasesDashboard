
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import streamlit as st
import json
import faiss
import numpy as np
import os
import torch
import networkx as nx
from sentence_transformers import SentenceTransformer
from pyvis.network import Network
from rd_agents.disease_agent import DiseaseAgent

# --------------------------------------------------
# Safety: force PyTorch only (no TensorFlow)
# --------------------------------------------------
os.environ["USE_TF"] = "0"
os.environ["TRANSFORMERS_NO_TF"] = "1"

# --------------------------------------------------
# Streamlit page config
# --------------------------------------------------
st.set_page_config(layout="wide")
st.title("🧬 BioLizard – Rare Disease Knowledge Graph Dashboard")

# --------------------------------------------------
# Device selection (CPU / CUDA)
# --------------------------------------------------
cuda_available = torch.cuda.is_available()

device_choice = st.sidebar.selectbox(
    "Compute device",
    options=["cuda", "cpu"] if cuda_available else ["cpu"],
    index=0
)

device = "cuda" if device_choice == "cuda" and cuda_available else "cpu"
st.sidebar.markdown(f"**Using device:** `{device}`")

# --------------------------------------------------
# Load processed data
# --------------------------------------------------
with open("data/processed/orphanet.json") as f:
    orphanet = json.load(f)

with open("data/processed/hpo_terms.json") as f:
    hpo_terms = json.load(f)

with open("data/processed/kg_edges.json") as f:
    kg_edges = json.load(f)

# --------------------------------------------------
# Load embedding model
# --------------------------------------------------
@st.cache_resource
def load_embedder(device):
    return SentenceTransformer(
        "hkunlp/instructor-base",
        device=device
    )

embedder = load_embedder(device)

disease_names = [d["name"] for d in orphanet]
disease_ids = [d["orpha_id"] for d in orphanet]

# --------------------------------------------------
# Build FAISS index
# --------------------------------------------------
@st.cache_resource
def build_faiss(names):
    embeddings = embedder.encode(
        names,
        convert_to_numpy=True,
        show_progress_bar=False
    )
    faiss.normalize_L2(embeddings)
    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)
    return index

faiss_index = build_faiss(disease_names)

# --------------------------------------------------
# User input
# --------------------------------------------------
phenotype_input = st.text_area(
    "Enter phenotypes (free text or HPO IDs, comma-separated)",
    "Polydactyly, Retinal dystrophy, Obesity"
)

if st.button("Run analysis"):

    # --------------------------------------------------
    # Phenotype → HPO mapping
    # --------------------------------------------------
    raw_terms = [t.strip() for t in phenotype_input.split(",")]
    user_hpo_ids = []

    for term in raw_terms:
        if term.upper().startswith("HP:"):
            user_hpo_ids.append(term)
            continue

        t = term.lower()
        for hp_id, hp in hpo_terms.items():
            if t in hp["name"].lower():
                user_hpo_ids.append(hp_id)
            for syn in hp.get("synonyms", []):
                if t in syn.lower():
                    user_hpo_ids.append(hp_id)

    user_hpo_ids = sorted(set(user_hpo_ids))

    # --------------------------------------------------
    # FAISS similarity search
    # --------------------------------------------------
    query_embedding = embedder.encode(
        ["; ".join(raw_terms)],
        convert_to_numpy=True,
        show_progress_bar=False
    )

    faiss.normalize_L2(query_embedding)
    scores, indices = faiss_index.search(query_embedding, 5)

    top_diseases = []
    for score, idx in zip(scores[0], indices[0]):
        top_diseases.append({
            "orpha_id": disease_ids[idx],
            "name": disease_names[idx],
            "score": float(score)
        })

    # --------------------------------------------------
    # Build NeDRex-style Knowledge Graph
    # --------------------------------------------------
    G = nx.DiGraph()
    G.add_node("Rare Disease", node_type="Class")

    for d in top_diseases:
        did = d["orpha_id"]
        dname = d["name"]

        # Disease node
        G.add_node(did, label=dname, node_type="Disease")
        G.add_edge(did, "Rare Disease", rel="is_a")

        # Identifier node
        identifier = f"ORPHA:{did}"
        G.add_node(identifier, node_type="Identifier")
        G.add_edge(did, identifier, rel="represented_by")

        # Gene associations
        for e in kg_edges:
            if e["src"] == did:
                gene = e["dst"]
                G.add_node(gene, node_type="Gene")
                G.add_edge(did, gene, rel="associated_with")

        # Phenotypes
        for hp in user_hpo_ids:
            G.add_node(hp, node_type="Phenotype")
            G.add_edge(did, hp, rel="has_phenotype")

    # --------------------------------------------------
    # Collect associated genes
    # --------------------------------------------------
    gene_rows = []
    for d in top_diseases:
        did = d["orpha_id"]
        for succ in G.successors(did):
            if G.nodes[succ].get("node_type") == "Gene":
                gene_rows.append({
                    "Disease": d["name"],
                    "Gene": succ
                })

    # --------------------------------------------------
    # LLM reasoning
    # --------------------------------------------------
    agent = DiseaseAgent(device=device)
    summary = agent.summarize(top_diseases, user_hpo_ids, G)

    # --------------------------------------------------
    # Display results
    # --------------------------------------------------
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("🔍 Top Candidate Diseases")
        st.table(top_diseases)

        st.subheader("🧬 Associated Genes")
        if gene_rows:
            st.table(gene_rows)
        else:
            st.write("No genes found.")

        st.subheader("🧠 LLM Reasoning")
        st.write(summary)

    with col2:
        st.subheader("🕸️ Knowledge Graph (NeDRex-style)")

        net = Network(
            height="600px",
            width="100%",
            bgcolor="#ffffff",
            font_color="#000000",
            directed=True
        )

        # Disable physics (static graph)
        net.toggle_physics(False)

        for node, data in G.nodes(data=True):
            ntype = data.get("node_type")

            if ntype == "Disease":
                net.add_node(
                    node,
                    label=data.get("label", node),
                    color="red",
                    size=35,
                    physics=False
                )
            elif ntype == "Gene":
                net.add_node(node, color="lightblue")
            elif ntype == "Phenotype":
                net.add_node(node, color="orange")
            elif ntype == "Class":
                net.add_node(node, color="gray", shape="box")
            elif ntype == "Identifier":
                net.add_node(node, color="green", shape="ellipse")
            else:
                net.add_node(node)

        for u, v, e in G.edges(data=True):
            net.add_edge(u, v, label=e.get("rel", ""))

        net.write_html("kg.html", open_browser=False)
        st.components.v1.html(
            open("kg.html", "r", encoding="utf-8").read(),
            height=650
        )
