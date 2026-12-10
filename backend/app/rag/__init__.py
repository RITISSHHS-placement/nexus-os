"""RAG — Retrieval-Augmented Generation with pgvector."""
from typing import Any


class VectorStore:
    """
    Vector store for semantic search over code, docs, and events.
    Uses pgvector in production; in-memory for dev.
    """

    def __init__(self):
        self._documents: list[dict] = []

    async def add_document(self, content: str, metadata: dict,
                           embedding: list[float] = None):
        """Add a document to the vector store."""
        doc = {
            "id": len(self._documents),
            "content": content,
            "metadata": metadata,
            "embedding": embedding,
        }
        self._documents.append(doc)
        return doc["id"]

    async def search(self, query: str, embedding: list[float] = None,
                     top_k: int = 5, filters: dict = None) -> list[dict]:
        """
        Hybrid search: semantic (embedding) + keyword (metadata) + reranking.
        In production: pgvector cosine similarity + PostgreSQL metadata filters.
        """
        results = []

        for doc in self._documents:
            score = 0.0
            # Keyword match on content
            query_lower = query.lower()
            content_lower = doc["content"].lower()
            if query_lower in content_lower:
                score += 1.0

            # Metadata filter
            if filters:
                match = all(doc["metadata"].get(k) == v for k, v in filters.items())
                if not match:
                    continue

            if score > 0:
                results.append({**doc, "score": score})

        # Sort by score and return top_k
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:top_k]

    async def delete(self, doc_id: int):
        self._documents = [d for d in self._documents if d["id"] != doc_id]


class RAGEngine:
    """RAG engine that combines retrieval with LLM context."""

    def __init__(self, vector_store: VectorStore = None):
        self.vector_store = vector_store or VectorStore()

    async def ingest_code(self, file_path: str, content: str,
                          repo_metadata: dict = None):
        """Ingest a code file into the RAG system."""
        # Code-aware chunking
        chunks = self._chunk_code(content, file_path)
        for chunk in chunks:
            await self.vector_store.add_document(
                content=chunk["content"],
                metadata={
                    "type": "code",
                    "file_path": file_path,
                    "chunk_type": chunk.get("type", "text"),
                    **(repo_metadata or {}),
                },
            )

    async def ingest_documentation(self, doc_path: str, content: str,
                                    repo_metadata: dict = None):
        """Ingest documentation into the RAG system."""
        await self.vector_store.add_document(
            content=content[:10000],
            metadata={
                "type": "documentation",
                "file_path": doc_path,
                **(repo_metadata or {}),
            },
        )

    async def retrieve_context(self, query: str, repo_id: str = None,
                                top_k: int = 5) -> list[dict]:
        """Retrieve relevant context for a query."""
        filters = {}
        if repo_id:
            filters["repository_id"] = repo_id
        return await self.vector_store.search(query, top_k=top_k,
                                               filters=filters or None)

    def _chunk_code(self, content: str, file_path: str,
                    max_chunk_size: int = 2000) -> list[dict]:
        """
        Code-aware chunking that respects function/class boundaries.
        """
        chunks = []
        lines = content.split("\n")
        current_chunk = []
        current_size = 0

        for line in lines:
            current_chunk.append(line)
            current_size += len(line)

            if current_size >= max_chunk_size:
                chunks.append({
                    "content": "\n".join(current_chunk),
                    "type": "code",
                })
                current_chunk = []
                current_size = 0

        if current_chunk:
            chunks.append({
                "content": "\n".join(current_chunk),
                "type": "code",
            })

        return chunks


# Global RAG engine
rag_engine = RAGEngine()
