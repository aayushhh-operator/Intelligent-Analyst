from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RetrievalDoc:
    title: str
    content: str


class SemanticRetriever:
    def __init__(self, docs: list[RetrievalDoc]) -> None:
        self.docs = docs

    def retrieve(self, query: str, top_k: int = 3) -> list[RetrievalDoc]:
        query_terms = {token.lower() for token in query.split() if token}
        ranked = []
        for doc in self.docs:
            doc_terms = {token.lower() for token in doc.content.split() if token}
            score = len(query_terms.intersection(doc_terms))
            ranked.append((score, doc))
        ranked.sort(key=lambda item: item[0], reverse=True)
        return [doc for score, doc in ranked[:top_k] if score > 0]
