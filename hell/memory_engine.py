import json
import os
from datetime import datetime

HISTORY_FILE = "/mnt/c/AI/Memory/history.json"
FINDINGS_FILE = "/mnt/c/AI/Memory/findings.json"

# Try ChromaDB, fall back to JSON if it fails
try:
    import chromadb
    _client = chromadb.PersistentClient(path="/mnt/c/AI/Memory/chromadb")
    _collection = _client.get_or_create_collection("hell_findings")
    CHROMA_OK = True
except Exception as e:
    print(f"[MEMORY] ChromaDB unavailable: {e}. Using JSON fallback.")
    CHROMA_OK = False


def _load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r") as f:
            content = f.read().strip()
            return json.loads(content) if content else default
    except Exception:
        return default


def _save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(data, f, indent=2)


def add_history(task):
    history = _load_json(HISTORY_FILE, [])
    history.append({"task": task, "timestamp": str(datetime.now())})
    _save_json(HISTORY_FILE, history)


def get_history():
    return _load_json(HISTORY_FILE, [])


def add_finding(text, metadata=None):
    if not text or not text.strip():
        return

    text = text[:3000]

    if CHROMA_OK:
        try:
            _collection.add(
                documents=[text],
                metadatas=[metadata or {"timestamp": str(datetime.now())}],
                ids=[str(abs(hash(text + str(datetime.now()))))]
            )
            return
        except Exception:
            pass

    findings = _load_json(FINDINGS_FILE, [])
    findings.append({"text": text[:500], "timestamp": str(datetime.now())})
    _save_json(FINDINGS_FILE, findings[-500:])


def semantic_search(query, n_results=5):
    if CHROMA_OK:
        try:
            results = _collection.query(query_texts=[query], n_results=n_results)
            return results["documents"][0] if results["documents"] else []
        except Exception:
            pass

    findings = _load_json(FINDINGS_FILE, [])
    query_lower = query.lower()
    matches = [f["text"] for f in findings if query_lower in f.get("text", "").lower()]
    return matches[:n_results]


def add_recommendation(rec):
    add_finding(rec, {"type": "recommendation"})


def get_findings():
    if CHROMA_OK:
        try:
            all_data = _collection.get()
            return all_data["documents"][:20] if all_data["documents"] else []
        except Exception:
            pass
    findings = _load_json(FINDINGS_FILE, [])
    return [f["text"] for f in findings[-20:]]


def get_recommendations():
    return []
