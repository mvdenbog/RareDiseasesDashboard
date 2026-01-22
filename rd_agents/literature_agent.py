from Bio import Entrez
Entrez.email='hackathon@example.com'
class LiteratureAgent:
    def query(self,q):
        h=Entrez.esearch(db='pubmed',term=q,retmax=5)
        return Entrez.read(h)['IdList']
