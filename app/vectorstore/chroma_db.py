"""Persistent ChromaDB vector store for YouTube Video RAG Chatbot."""

import json
import logging
import os
import sqlite3
from pathlib import Path
from typing import Any, Dict, List, Optional

import chromadb
import numpy as np
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


class ChromaDBError(Exception):
    """Raised when ChromaDB operations fail."""


class ChromaDBConnectionError(ChromaDBError):
    """Raised when ChromaDB connection fails."""


# Configuration defaults
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
CHROMA_COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "youtube_transcripts")


def _get_chroma_path() -> str:
    return os.getenv("CHROMA_DB_PATH", CHROMA_DB_PATH)


def _get_collection_name() -> str:
    return os.getenv("CHROMA_COLLECTION_NAME", CHROMA_COLLECTION_NAME)


class _SQLiteVectorCollection:
    """Local persistent SQLite + NumPy fallback when ChromaDB native bindings are blocked."""

    def __init__(self, db_dir: str, collection_name: str):
        Path(db_dir).mkdir(parents=True, exist_ok=True)
        self.db_file = str(Path(db_dir) / "local_vectors.sqlite3")
        self.collection_name = collection_name
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_file, timeout=30.0)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS vector_chunks (
                    collection_name TEXT NOT NULL,
                    id TEXT NOT NULL,
                    video_id TEXT NOT NULL,
                    document TEXT NOT NULL,
                    embedding_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    PRIMARY KEY (collection_name, id)
                )
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_vector_chunks_video
                ON vector_chunks (collection_name, video_id)
                """
            )

    def count(self) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) FROM vector_chunks WHERE collection_name = ?",
                (self.collection_name,),
            ).fetchone()
            return int(row[0]) if row else 0

    def upsert(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]],
    ) -> None:
        rows = []
        for chunk_id, emb, doc, meta in zip(ids, embeddings, documents, metadatas):
            video_id = str((meta or {}).get("video_id", ""))
            rows.append((
                self.collection_name,
                str(chunk_id),
                video_id,
                str(doc),
                json.dumps(emb),
                json.dumps(meta or {}),
            ))
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT OR REPLACE INTO vector_chunks
                    (collection_name, id, video_id, document, embedding_json, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                rows,
            )

    def get(
        self,
        where: Optional[Dict[str, Any]] = None,
        include: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        include_set = set(include or ["documents", "metadatas"])
        query = "SELECT id, document, metadata_json FROM vector_chunks WHERE collection_name = ?"
        params: List[Any] = [self.collection_name]

        if where and "video_id" in where:
            query += " AND video_id = ?"
            params.append(str(where["video_id"]))

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        out: Dict[str, Any] = {"ids": [row[0] for row in rows]}
        if "documents" in include_set:
            out["documents"] = [row[1] for row in rows]
        if "metadatas" in include_set:
            out["metadatas"] = [json.loads(row[2]) for row in rows]
        return out

    def delete(self, ids: List[str]) -> None:
        if not ids:
            return
        placeholders = ",".join("?" for _ in ids)
        with self._connect() as conn:
            conn.execute(
                f"DELETE FROM vector_chunks WHERE collection_name = ? AND id IN ({placeholders})",
                [self.collection_name, *[str(i) for i in ids]],
            )

    def query(
        self,
        query_embeddings: Optional[List[List[float]]] = None,
        query_texts: Optional[List[str]] = None,
        n_results: int = 4,
        where: Optional[Dict[str, Any]] = None,
        include: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        if not query_embeddings or not query_embeddings[0]:
            raise ChromaDBError("Fallback vector store requires query_embeddings")

        q_vec = np.asarray(query_embeddings[0], dtype=np.float32)
        q_norm = float(np.linalg.norm(q_vec))

        sql = (
            "SELECT id, document, embedding_json, metadata_json "
            "FROM vector_chunks WHERE collection_name = ?"
        )
        params: List[Any] = [self.collection_name]
        if where and "video_id" in where:
            sql += " AND video_id = ?"
            params.append(str(where["video_id"]))

        with self._connect() as conn:
            rows = conn.execute(sql, params).fetchall()

        scored = []
        for chunk_id, doc, emb_json, meta_json in rows:
            c_vec = np.asarray(json.loads(emb_json), dtype=np.float32)
            if c_vec.shape != q_vec.shape:
                continue
            c_norm = float(np.linalg.norm(c_vec))
            if q_norm > 0.0 and c_norm > 0.0:
                cosine_sim = float(np.dot(q_vec, c_vec) / (q_norm * c_norm))
                distance = max(0.0, min(2.0, 1.0 - cosine_sim))
            else:
                distance = 1.0
            scored.append((distance, chunk_id, doc, json.loads(meta_json)))

        scored.sort(key=lambda item: item[0])
        top = scored[:n_results]

        return {
            "ids": [[item[1] for item in top]],
            "documents": [[item[2] for item in top]],
            "metadatas": [[item[3] for item in top]],
            "distances": [[item[0] for item in top]],
        }


def _is_native_dll_blocked(exc: Exception) -> bool:
    """Return True when ChromaDB failed because its native Rust DLL was blocked."""
    msg = str(exc)
    return (
        isinstance(exc, (ImportError, OSError))
        and (
            "chromadb_rust_bindings" in msg
            or "DLL load failed" in msg
            or "Application Control" in msg
        )
    ) or "chromadb_rust_bindings" in msg or "Application Control" in msg


def get_vector_store():
    """Initialize or connect to the persistent ChromaDB collection.

    Falls back to a persistent SQLite + NumPy store if ChromaDB's native
    bindings are blocked by an OS Application Control policy.

    Returns:
        ChromaDB Collection (or compatible persistent fallback collection).
    """
    db_path = _get_chroma_path()
    collection_name = _get_collection_name()
    try:
        client = chromadb.PersistentClient(path=db_path)
        collection = client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"},
        )
        return collection
    except Exception as e:
        if _is_native_dll_blocked(e):
            logger.warning(
                "ChromaDB native bindings blocked (%s); using SQLite + NumPy local vector store at %s",
                e,
                db_path,
            )
            return _SQLiteVectorCollection(db_path, collection_name)
        logger.error("Failed to initialize ChromaDB: %s", e)
        raise ChromaDBConnectionError(
            f"Could not connect to ChromaDB at {db_path}: {e}"
        )


def add_chunks(chunks: List[Dict]) -> int:
    """Insert or update transcript chunks with embeddings.

    Args:
        chunks: List of chunk dicts with at minimum:
            - 'id': chunk identifier string
            - 'embedding': embedding vector list
            - 'text': chunk text content
            - 'video_id': source video identifier
            - 'start': earliest source time in seconds
            - 'end': latest source time in seconds

    Returns:
        Number of chunks indexed.
    """
    if not chunks:
        return 0

    try:
        collection = get_vector_store()

        ids: List[str] = []
        embeddings: List[List[float]] = []
        documents: List[str] = []
        metadatas: List[Dict[str, Any]] = []
        video_ids_seen: set[str] = set()

        for chunk in chunks:
            chunk_id = chunk.get("id") or chunk.get("chunk_id", "")
            embedding = chunk.get("embedding", [])
            text = chunk.get("text", "")
            video_id = chunk.get("video_id", "")

            if not chunk_id or not embedding or not text or not video_id:
                logger.warning("Skipping chunk with missing required fields: %s", chunk_id or "<no-id>")
                continue

            metadata: Dict[str, Any] = {
                "video_id": str(video_id),
                "chunk_id": str(chunk.get("chunk_id", chunk_id)),
                "start": float(chunk.get("start", 0.0)),
                "end": float(chunk.get("end", 0.0)),
            }

            for key, value in chunk.items():
                if key not in ("id", "embedding", "text", "video_id", "chunk_id", "start", "end"):
                    if isinstance(value, (str, int, float, bool)):
                        metadata[key] = value

            ids.append(chunk_id)
            embeddings.append(embedding)
            documents.append(text)
            metadatas.append(metadata)
            video_ids_seen.add(str(video_id))

        if not ids:
            raise ChromaDBError("No valid chunks with embeddings to index")

        collection.upsert(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

        # Remove obsolete chunks from prior indexing of the same video(s)
        new_id_set = set(ids)
        for vid in video_ids_seen:
            existing = collection.get(where={"video_id": vid}, include=[])
            stale_ids = [eid for eid in (existing.get("ids") or []) if eid not in new_id_set]
            if stale_ids:
                collection.delete(ids=stale_ids)

        logger.info("Successfully indexed %d chunks", len(ids))
        return len(ids)

    except ChromaDBError:
        raise
    except Exception as e:
        logger.error("Failed to add chunks to ChromaDB: %s", e)
        raise ChromaDBError(f"ChromaDB insertion failed: {e}")


def search_chunks(
    query: Optional[str] = None,
    video_id: str = "",
    top_k: int = 4,
    query_embedding: Optional[List[float]] = None,
) -> List[Dict]:
    """Retrieve relevant chunks for a question from the active video.

    Args:
        query: User's question or search query (used only if query_embedding is None).
        video_id: Active video ID to filter retrieval.
        top_k: Number of top chunks to retrieve.
        query_embedding: Pre-computed embedding vector for the query.

    Returns:
        List of result dicts with 'id', 'text', 'metadata', and 'distance' keys.
        Empty list if no relevant chunks found.
    """
    if not video_id or (query_embedding is None and not query):
        return []

    try:
        collection = get_vector_store()
        total_count = collection.count()
        if total_count == 0:
            return []

        n_results = max(1, min(top_k, total_count))

        query_kwargs: Dict[str, Any] = {
            "n_results": n_results,
            "where": {"video_id": video_id},
            "include": ["documents", "metadatas", "distances"],
        }
        if query_embedding is not None:
            query_kwargs["query_embeddings"] = [query_embedding]
        else:
            query_kwargs["query_texts"] = [query]

        results = collection.query(**query_kwargs)

        formatted_results: List[Dict] = []
        ids_batch = results.get("ids") or [[]]
        docs_batch = results.get("documents") or [[]]
        metas_batch = results.get("metadatas") or [[]]
        dists_batch = results.get("distances") or [[]]

        ids_list = ids_batch[0] if ids_batch else []
        docs_list = docs_batch[0] if docs_batch else []
        metas_list = metas_batch[0] if metas_batch else []
        dists_list = dists_batch[0] if dists_batch else []

        for i, doc in enumerate(docs_list):
            if not doc:
                continue
            formatted_results.append({
                "id": ids_list[i] if i < len(ids_list) else "",
                "text": doc,
                "metadata": metas_list[i] if i < len(metas_list) and metas_list[i] else {},
                "distance": dists_list[i] if i < len(dists_list) else 1.0,
            })

        return formatted_results

    except Exception as e:
        logger.error("Failed to search ChromaDB: %s", e)
        return []


def get_collection_info() -> Dict[str, Any]:
    """Get information about the current ChromaDB collection.

    Returns:
        Dict with collection metadata (count, name, etc.).
    """
    db_path = _get_chroma_path()
    collection_name = _get_collection_name()
    try:
        collection = get_vector_store()
        count = collection.count()

        return {
            "name": collection_name,
            "path": db_path,
            "document_count": count,
        }
    except Exception as e:
        logger.error("Failed to get collection info: %s", e)
        return {
            "name": collection_name,
            "path": db_path,
            "document_count": 0,
            "error": str(e),
        }