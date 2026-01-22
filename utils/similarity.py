def hpo_similarity(a,b):
    return len(set(a)&set(b))/max(1,len(a))
