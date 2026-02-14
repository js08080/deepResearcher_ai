"""
RAG Pipeline - Retrieval-Augmented Generation using vector embeddings.
Manages document ingestion, semantic search, and retrieval.
"""

import logging
from typing import List, Dict, Any, Optional
from pathlib import Path

from src.core.types import PaperMetadata, NewsArticle, WebSource
from src.core.settings import get_settings

logger = logging.getLogger(__name__)


class RAGPipeline:
    """
    Retrieval-Augmented Generation pipeline.
    Manages vector embeddings and semantic search across research sources.
    """

    def __init__(self, db_path: str = None, model_name: str = None):
        """
        Initialize RAG pipeline.

        Args:
            db_path: Path to Chroma database
            model_name: Embedding model name
        """
        if db_path is None:
            settings = get_settings()
            db_path = settings.chroma_db_dir

        if model_name is None:
            settings = get_settings()
            model_name = settings.embedding_model

        self.db_path = db_path
        self.model_name = model_name
        self.collections = {}

        try:
            import chromadb

            # Initialize Chroma client
            self.client = chromadb.PersistentClient(path=db_path)
            
            # Initialize embedding model
            from sentence_transformers import SentenceTransformer
            self.embedding_model = SentenceTransformer(model_name)
            
            logger.info(f"RAG Pipeline initialized: {model_name}")

        except ImportError as e:
            logger.warning(f"RAG dependencies not available: {e}")
            self.client = None
            self.embedding_model = None

    def ingest_papers(self, papers: List[PaperMetadata]) -> int:
        """
        Ingest academic papers into vector database.

        Args:
            papers: List of paper metadata

        Returns:
            Number of documents ingested
        """
        if not self.client or not self.embedding_model:
            logger.warning("Chroma client not available, skipping paper ingestion")
            return 0

        try:
            collection = self.client.get_or_create_collection(
                name="papers",
                metadata={"hnsw:space": "cosine"}
            )

            ingested = 0

            for paper in papers:
                # Extract text to embed
                text_to_embed = f"{paper.get('title', '')} {paper.get('abstract', '')}"

                if not text_to_embed.strip():
                    continue

                # Create embedding
                embedding = self.embedding_model.encode(text_to_embed).tolist()

                # Add to collection
                collection.add(
                    ids=[paper.get("arxiv_id", f"paper_{ingested}")],
                    embeddings=[embedding],
                    documents=[text_to_embed],
                    metadatas=[{
                        "source": "arxiv",
                        "arxiv_id": paper.get("arxiv_id"),
                        "title": paper.get("title"),
                        "relevance": paper.get("relevance_score", 0),
                    }]
                )

                ingested += 1

            logger.info(f"Ingested {ingested} papers into vector DB")
            return ingested

        except Exception as e:
            logger.error(f"Error ingesting papers: {e}")
            return 0

    def ingest_news(self, articles: List[NewsArticle]) -> int:
        """
        Ingest news articles into vector database.

        Args:
            articles: List of news articles

        Returns:
            Number of documents ingested
        """
        if not self.client or not self.embedding_model:
            logger.warning("Chroma client not available, skipping article ingestion")
            return 0

        try:
            collection = self.client.get_or_create_collection(
                name="news",
                metadata={"hnsw:space": "cosine"}
            )

            ingested = 0

            for article in articles:
                text_to_embed = f"{article.get('title', '')} {article.get('description', '')}"

                if not text_to_embed.strip():
                    continue

                embedding = self.embedding_model.encode(text_to_embed).tolist()

                collection.add(
                    ids=[f"news_{ingested}"],
                    embeddings=[embedding],
                    documents=[text_to_embed],
                    metadatas=[{
                        "source": "news",
                        "title": article.get("title"),
                        "source_name": article.get("source_name"),
                        "credibility": article.get("credibility_score", 0),
                    }]
                )

                ingested += 1

            logger.info(f"Ingested {ingested} news articles into vector DB")
            return ingested

        except Exception as e:
            logger.error(f"Error ingesting articles: {e}")
            return 0

    def ingest_web(self, sources: List[WebSource]) -> int:
        """
        Ingest web search results into vector database.

        Args:
            sources: List of web sources

        Returns:
            Number of documents ingested
        """
        if not self.client or not self.embedding_model:
            logger.warning("Chroma client not available, skipping web source ingestion")
            return 0

        try:
            collection = self.client.get_or_create_collection(
                name="web",
                metadata={"hnsw:space": "cosine"}
            )

            ingested = 0

            for source in sources:
                text_to_embed = f"{source.get('title', '')} {source.get('snippet', '')}"

                if not text_to_embed.strip():
                    continue

                embedding = self.embedding_model.encode(text_to_embed).tolist()

                collection.add(
                    ids=[f"web_{ingested}"],
                    embeddings=[embedding],
                    documents=[text_to_embed],
                    metadatas=[{
                        "source": "web",
                        "title": source.get("title"),
                        "domain": source.get("domain"),
                        "authority": source.get("domain_authority", 0),
                    }]
                )

                ingested += 1

            logger.info(f"Ingested {ingested} web sources into vector DB")
            return ingested

        except Exception as e:
            logger.error(f"Error ingesting web sources: {e}")
            return 0

    async def semantic_search(
        self,
        query: str,
        top_k: int = 5,
        source_type: str = "all",
        similarity_threshold: float = 0.7,
    ) -> List[Dict[str, Any]]:
        """
        Semantic search across vector database.

        Args:
            query: Search query
            top_k: Number of results to return
            source_type: Filter by source type (all, papers, news, web)
            similarity_threshold: Minimum similarity score

        Returns:
            List of matching documents with scores
        """
        if not self.client or not self.embedding_model:
            logger.warning("Chroma client not available, returning empty results")
            return []

        try:
            # Encode query
            query_embedding = self.embedding_model.encode(query).tolist()

            results = []

            # Search papers
            if source_type in ["all", "papers"]:
                try:
                    paper_collection = self.client.get_collection(name="papers")
                    paper_results = paper_collection.query(
                        query_embeddings=[query_embedding],
                        n_results=top_k
                    )

                    if paper_results and paper_results.get("documents"):
                        for i, doc in enumerate(paper_results["documents"][0]):
                            distance = paper_results.get("distances", [[]])[0][i] if paper_results.get("distances") else 0
                            similarity = 1 - distance  # Convert distance to similarity
                            
                            if similarity >= similarity_threshold:
                                results.append({
                                    "document": doc,
                                    "source_type": "papers",
                                    "similarity": similarity,
                                    "metadata": paper_results.get("metadatas", [[]])[0][i] if paper_results.get("metadatas") else {},
                                })
                except Exception as e:
                    logger.warning(f"Error searching papers: {e}")

            # Search news
            if source_type in ["all", "news"]:
                try:
                    news_collection = self.client.get_collection(name="news")
                    news_results = news_collection.query(
                        query_embeddings=[query_embedding],
                        n_results=top_k
                    )

                    if news_results and news_results.get("documents"):
                        for i, doc in enumerate(news_results["documents"][0]):
                            distance = news_results.get("distances", [[]])[0][i] if news_results.get("distances") else 0
                            similarity = 1 - distance

                            if similarity >= similarity_threshold:
                                results.append({
                                    "document": doc,
                                    "source_type": "news",
                                    "similarity": similarity,
                                    "metadata": news_results.get("metadatas", [[]])[0][i] if news_results.get("metadatas") else {},
                                })
                except Exception as e:
                    logger.warning(f"Error searching news: {e}")

            # Search web
            if source_type in ["all", "web"]:
                try:
                    web_collection = self.client.get_collection(name="web")
                    web_results = web_collection.query(
                        query_embeddings=[query_embedding],
                        n_results=top_k
                    )

                    if web_results and web_results.get("documents"):
                        for i, doc in enumerate(web_results["documents"][0]):
                            distance = web_results.get("distances", [[]])[0][i] if web_results.get("distances") else 0
                            similarity = 1 - distance

                            if similarity >= similarity_threshold:
                                results.append({
                                    "document": doc,
                                    "source_type": "web",
                                    "similarity": similarity,
                                    "metadata": web_results.get("metadatas", [[]])[0][i] if web_results.get("metadatas") else {},
                                })
                except Exception as e:
                    logger.warning(f"Error searching web: {e}")

            # Sort by similarity and return top_k
            results.sort(key=lambda x: x.get("similarity", 0), reverse=True)
            logger.info(f"Semantic search found {len(results)} results for: {query}")

            return results[:top_k]

        except Exception as e:
            logger.error(f"Semantic search failed: {e}")
            return []

    def clear_all(self) -> None:
        """Clear all collections from vector database."""
        if not self.client:
            return

        try:
            for name in ["papers", "news", "web"]:
                try:
                    self.client.delete_collection(name=name)
                except Exception:
                    pass

            logger.info("Cleared all vector DB collections")
        except Exception as e:
            logger.error(f"Error clearing vector DB: {e}")

    def get_stats(self) -> Dict[str, Any]:
        """Get vector DB statistics."""
        stats = {
            "db_path": self.db_path,
            "model": self.model_name,
            "collections": {},
        }

        if self.client:
            for name in ["papers", "news", "web"]:
                try:
                    collection = self.client.get_collection(name=name)
                    stats["collections"][name] = {
                        "document_count": collection.count(),
                    }
                except Exception:
                    stats["collections"][name] = {"document_count": 0}

        return stats


# Global RAG pipeline instance
_rag_pipeline = None


def get_rag_pipeline(db_path: str = None) -> RAGPipeline:
    """Get or create global RAG pipeline instance."""
    global _rag_pipeline
    if _rag_pipeline is None:
        _rag_pipeline = RAGPipeline(db_path=db_path)
    return _rag_pipeline
