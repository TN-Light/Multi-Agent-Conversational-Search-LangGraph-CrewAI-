"""Hybrid retrieval system."""

import chromadb
import json
import os
from typing import List, Dict, Any
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer
from neo4j import GraphDatabase

class HybridRetriever:
    """
    A hybrid retriever that combines keyword (BM25) and vector search (ChromaDB).
    """

    def __init__(self):
        self.name = "HybridRetriever"
        self.documents = [
            "Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to the natural intelligence displayed by humans and animals.",
            "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
            "CrewAI is a framework for orchestrating role-playing, autonomous AI agents.",
            "A hybrid retrieval system combines multiple retrieval methods, such as keyword-based search and vector search.",
            "The capital of France is Paris.",
            "The mitochondria is the powerhouse of the cell."
        ]

        # Keyword search setup
        self.tokenized_corpus = [doc.split(" ") for doc in self.documents]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

        # Vector search setup
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        self.chroma_client = chromadb.Client()  # In-memory client
        self.collection = self.chroma_client.get_or_create_collection(name="hybrid_retrieval")

        if self.collection.count() == 0:
            self._populate_vector_db()

        # Graph search setup
        uri = "bolt://localhost:7687"
        user = "neo4j"
        password = os.getenv("NEO4J_PASSWORD", "password")
        self.neo4j_driver = GraphDatabase.driver(uri, auth=(user, password))

        with self.neo4j_driver.session() as session:
            result = session.run("MATCH (n) RETURN count(n) as count")
            if result.single()["count"] == 0:
                self._populate_graph_db()

    def _populate_vector_db(self):
        """Generates embeddings and populates the ChromaDB collection."""
        embeddings = self.embedding_model.encode(self.documents)
        self.collection.add(
            embeddings=embeddings,
            documents=self.documents,
            ids=[f"doc_{i}" for i in range(len(self.documents))]
        )

    def _populate_graph_db(self):
        """Populates the Neo4j database from JSON files."""
        with self.neo4j_driver.session() as session:
            # Load entities
            with open('data/graphs/entities.json', 'r') as f:
                entities = json.load(f)
            for entity in entities:
                session.run("CREATE (n:Entity {name: $name, type: $type, description: $description})", **entity)

            # Load relationships
            with open('data/graphs/relationships.json', 'r') as f:
                relationships = json.load(f)
            for rel in relationships:
                session.run(
                    "MATCH (a:Entity {name: $source}), (b:Entity {name: $target}) "
                    f"CREATE (a)-[:{rel['type']}]->(b)",
                    **rel
                )

    async def _vector_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Performs vector search using ChromaDB."""
        query_embedding = self.embedding_model.encode([query])
        results = self.collection.query(
            query_embeddings=query_embedding,
            n_results=top_k
        )

        formatted_results = []
        if results and results["documents"]:
            for i, doc in enumerate(results["documents"][0]):
                formatted_results.append({
                    "content": doc,
                    "score": results["distances"][0][i],
                    "source": results["ids"][0][i],
                    "type": "vector"
                })
        return formatted_results

    async def _graph_search(self, query: str) -> List[Dict[str, Any]]:
        """Performs graph search using Neo4j."""
        # Simple entity extraction
        entities = [e["name"] for e in json.load(open('data/graphs/entities.json'))]
        found_entities = [e for e in entities if e.lower() in query.lower()]

        if not found_entities:
            return []

        with self.neo4j_driver.session() as session:
            # Find 1-hop neighbors of the found entities
            cypher_query = (
                "MATCH (e:Entity)-[r]-(neighbor) "
                "WHERE e.name IN $entities "
                "RETURN e.name as entity, type(r) as relation, neighbor.name as neighbor, neighbor.description as description"
            )
            result = session.run(cypher_query, entities=found_entities)

            graph_docs = []
            for record in result:
                graph_docs.append({
                    "content": f"{record['entity']} {record['relation']} {record['neighbor']}: {record['description']}",
                    "score": 1.0,  # Placeholder score
                    "source": record['neighbor'],
                    "type": "graph"
                })
            return graph_docs

    async def _keyword_search(self, query: str, top_k: int) -> List[Dict[str, Any]]:
        """Performs keyword search using BM25."""
        tokenized_query = query.split(" ")
        doc_scores = self.bm25.get_scores(tokenized_query)

        top_n_indices = sorted(range(len(doc_scores)), key=lambda i: doc_scores[i], reverse=True)[:top_k]

        return [
            {
                "content": self.documents[i],
                "score": doc_scores[i],
                "source": f"doc_{i}",
                "type": "keyword"
            }
            for i in top_n_indices if doc_scores[i] > 0
        ]

    def _normalize_scores(self, results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Normalizes scores to a 0-1 range."""
        scores = [res["score"] for res in results]
        min_score, max_score = min(scores), max(scores)
        if max_score == min_score:
            return results
        for res in results:
            res["score"] = (res["score"] - min_score) / (max_score - min_score)
        return results

    async def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Retrieve and combine results from all search methods."""
        keyword_results = self._normalize_scores(await self._keyword_search(query, top_k))
        vector_results = self._normalize_scores(await self._vector_search(query, top_k))
        graph_results = await self._graph_search(query) # Scores are already 1.0

        # Combine results
        combined_results = {}
        for res in keyword_results:
            if res["content"] not in combined_results:
                combined_results[res["content"]] = {"score": 0, "source": res["source"]}
            combined_results[res["content"]]["score"] += res["score"] * float(os.getenv("KEYWORD_SEARCH_WEIGHT", 0.4))

        for res in vector_results:
            if res["content"] not in combined_results:
                combined_results[res["content"]] = {"score": 0, "source": res["source"]}
            combined_results[res["content"]]["score"] += res["score"] * float(os.getenv("VECTOR_SEARCH_WEIGHT", 0.4))

        for res in graph_results:
            if res["content"] not in combined_results:
                combined_results[res["content"]] = {"score": 0, "source": res["source"]}
            combined_results[res["content"]]["score"] += res["score"] * float(os.getenv("GRAPH_SEARCH_WEIGHT", 0.2))

        # Sort and format final results
        sorted_results = sorted(combined_results.items(), key=lambda item: item[1]["score"], reverse=True)

        final_results = [
            {
                "content": content,
                "score": data["score"],
                "source": data["source"],
            }
            for content, data in sorted_results[:top_k]
        ]

        return final_results
