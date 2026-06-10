from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from knowledge import CANDIDATES


def _build_docs():
    docs = {}
    for name, attrs in CANDIDATES.items():
        words = [name.lower()]
        for key in (
            "mammal",
            "bird",
            "fish",
            "reptile",
            "insect",
            "amphibian",
            "big",
            "tiny",
            "wild",
            "pet",
            "predator",
            "water",
            "land",
            "air",
        ):
            if attrs.get(key):
                words.append(key)
        docs[name] = " ".join(words)
    return docs


class CandidateRanker:
    def __init__(self):
        self.docs = _build_docs()
        self.vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(1, 2))
        self.vectors = self.vectorizer.fit_transform(list(self.docs.values()))
        self.names = list(self.docs.keys())

    def rank_by_attributes(self, remaining, query_attrs):
        # Rule-based score first
        scores = {
            c: sum(1 for a in query_attrs if CANDIDATES[c].get(a, False))
            for c in remaining
        }
        # ML similarity boost using TF-IDF vectors
        if query_attrs:
            query_vec = self.vectorizer.transform([" ".join(query_attrs)])
            for i, c in enumerate(self.names):
                if c in remaining:
                    sim = self.vectors[i].dot(query_vec.T).toarray()[0][0]
                    scores[c] += sim * 0.5  # small ML tie-breaker
        return sorted(scores.items(), key=lambda x: x[1], reverse=True)

    def get_top_candidates(self, remaining, count=3):
        return remaining[:count]


class CandidateClusterer:
    def __init__(self, n_clusters=5):
        self.n_clusters = min(n_clusters, len(CANDIDATES))
        self.docs = _build_docs()
        self.vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(1, 2))
        self.vectors = self.vectorizer.fit_transform(list(self.docs.values()))
        self.names = list(self.docs.keys())
        try:
            self.kmeans = KMeans(
                n_clusters=self.n_clusters, random_state=42, n_init=10
            )
            self.kmeans.fit(self.vectors)
            self.labels = self.kmeans.labels_
        except Exception:
            self.kmeans = None
            self.labels = [0] * len(self.names)

    def get_cluster_id(self, candidate):
        if candidate not in self.names:
            return -1
        return int(self.labels[self.names.index(candidate)])


ranker = CandidateRanker()
clusterer = CandidateClusterer(n_clusters=6)