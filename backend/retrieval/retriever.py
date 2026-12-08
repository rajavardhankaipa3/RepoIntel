
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class CodeRetriever:

    def __init__(self):

        self.vectorizer = TfidfVectorizer(
            lowercase=True,
            token_pattern=r"(?u)\b\w+\b",
            ngram_range=(1, 2),
            sublinear_tf=True
        )

        self.chunks = []
        self.matrix = None

    def index(self, chunks: list[dict]):

        self.chunks = chunks
        self.matrix = None

        if not chunks:
            return

        documents = [
            f"{chunk['name']} "
            f"{chunk['file']} "
            f"{chunk['content']}"
            for chunk in chunks
        ]

        try:
            self.matrix = (
                self.vectorizer.fit_transform(
                    documents
                )
            )

        except ValueError:
            self.matrix = None

    def search(
        self,
        query: str,
        top_k: int = 5
    ) -> list[dict]:

        if self.matrix is None:
            return []

        if not query.strip() or top_k <= 0:
            return []

        query_vector = (
            self.vectorizer.transform([query])
        )

        scores = cosine_similarity(
            query_vector,
            self.matrix
        ).flatten()

        ranked_indices = scores.argsort()[::-1]

        results = []

        for index in ranked_indices:

            if scores[index] <= 0:
                continue

            chunk = self.chunks[index].copy()

            chunk["score"] = round(
                float(scores[index]), 4
            )

            results.append(chunk)

            if len(results) >= top_k:
                break

        return results
