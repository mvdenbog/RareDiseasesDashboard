import json
from utils.similarity import hpo_similarity
class GeneAgent:
    def __init__(self):
        self.data=json.load(open('data/processed/gene_hpo.json'))
    def query(self,phenos):
        return sorted({g:hpo_similarity(phenos,p)
        for g,p in self.data.items()}.items(), key=lambda x:x[1], reverse=True)
