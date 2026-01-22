#!/bin/bash

# singularity exec --nv ~/Singularity/DataScience/sif_img.sif bash -l

export HF_HOME=~/.cache/huggingface

bash scripts/download_data.sh
python scripts/parse_orphanet.py
python scripts/parse_hpo.py
python scripts/extract_kg.py
python rag/build_faiss_local.py
streamlit run ui/app_local6.py
