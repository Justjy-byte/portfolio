"""检索层：ChromaDB（中文向量）+ TF-IDF，混合检索。

向量 embedding 提供方见 embeddings.py：
- 默认本机 BAAI/bge-small-zh-v1.5（中文训练，ONNX 本地跑）；
- EMBEDDING_PROVIDER=siliconflow 时用 SiliconFlow 的 BAAI/bge-m3。
建索引时把用的是哪个 embedding 模型写进 vector_index.json，
查询时按记录重建同一个 embedder——查和建必须用同一个模型，
否则向量不在一个空间里，结果全错。

TF-IDF（scikit-learn，char_wb 字词 n-gram）仍保留做第二路信号：
中文关键词匹配强，能补向量漏掉的字面命中。两路用倒数排名融合
（RRF, k=60）合并，权重用实测定（见 eval.py）。
"""

import json
from pathlib import Path

COLLECTION_NAME = "project-docs"


# ---------------- TF-IDF ----------------

class TfidfRetriever:
    def __init__(self, index_path):
        self.index_path = Path(index_path)

    def build(self, chunks):
        from sklearn.feature_extraction.text import TfidfVectorizer

        self.chunks = chunks
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))
        self.matrix = self.vectorizer.fit_transform([c["text"] for c in chunks])
        self._save()

    def _save(self):
        data = {
            "backend": "tfidf",
            "analyzer": "char_wb",
            "ngram_range": [2, 4],
            "chunks": self.chunks,
            "vocabulary": self.vectorizer.vocabulary_,
            "idf": self.vectorizer.idf_.tolist(),
        }
        self.index_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def load(self):
        from sklearn.feature_extraction.text import TfidfVectorizer
        import numpy as np

        data = json.loads(self.index_path.read_text(encoding="utf-8"))
        self.chunks = data["chunks"]
        self.vectorizer = TfidfVectorizer(
            analyzer=data.get("analyzer", "char_wb"),
            ngram_range=tuple(data.get("ngram_range", [2, 4])),
            vocabulary=data["vocabulary"],
        )
        self.vectorizer.idf_ = np.array(data["idf"])
        self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])
        return self

    def search(self, query, k=5):
        from sklearn.metrics.pairwise import cosine_similarity

        q = self.vectorizer.transform([query])
        sims = cosine_similarity(q, self.matrix)[0]
        order = sims.argsort()[::-1][:k]
        return [
            {**self.chunks[i], "score": round(float(sims[i]), 4)}
            for i in order
        ]


# ---------------- ChromaDB 向量（显式中文 embedding） ----------------

class ChromaRetriever:
    def __init__(self, persist_dir, embedder=None):
        self.persist_dir = Path(persist_dir)
        self.embedder = embedder  # None 时用 Chroma 默认 embedding（旧行为）

    def build(self, chunks):
        import chromadb

        client = chromadb.PersistentClient(path=str(self.persist_dir))
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        coll = client.get_or_create_collection(COLLECTION_NAME)
        kwargs = dict(
            ids=[f"chunk-{i}" for i in range(len(chunks))],
            documents=[c["text"] for c in chunks],
            metadatas=[{"source": c["source"], "heading": c["heading"]} for c in chunks],
        )
        if self.embedder is not None:
            kwargs["embeddings"] = self.embedder.embed([c["text"] for c in chunks])
        coll.add(**kwargs)
        return len(chunks)

    def search(self, query, k=5):
        import chromadb

        client = chromadb.PersistentClient(path=str(self.persist_dir))
        coll = client.get_collection(COLLECTION_NAME)
        if self.embedder is not None:
            res = coll.query(
                query_embeddings=[self.embedder.embed([query])[0]], n_results=k
            )
        else:
            res = coll.query(query_texts=[query], n_results=k)
        out = []
        for doc, meta, dist in zip(
            res["documents"][0], res["metadatas"][0], res["distances"][0]
        ):
            out.append({
                "text": doc,
                "source": meta["source"],
                "heading": meta["heading"],
                # Chroma 返回的是距离，越小越相似；换算成 0~1 的相似度方便展示
                "score": round(max(0.0, 1.0 - float(dist)), 4),
            })
        return out


# ---------------- 混合检索：向量 + TF-IDF ----------------

class HybridRetriever:
    """两路同时查，用倒数排名融合（RRF, k=60）合并结果。

    权重用 eval.py 实测定。第一版权重是 Chroma 1.0、TF-IDF 2.0，
    因为当时向量是英文模型、只能靠 TF-IDF 兜底；换成中文 embedding
    后向量一路变强了，权重也要跟着改（见 README 实测表）。
    分数只用于排序展示，不代表置信度。
    """

    def __init__(self, chroma, tfidf, chroma_weight=2.0, tfidf_weight=1.0):
        self.chroma = chroma
        self.tfidf = tfidf
        self.chroma_weight = chroma_weight
        self.tfidf_weight = tfidf_weight

    def search(self, query, k=5):
        rrf = {}
        order = {}
        for weight, retr in ((self.chroma_weight, self.chroma), (self.tfidf_weight, self.tfidf)):
            try:
                results = retr.search(query, k=10)
            except Exception:
                continue
            for rank, r in enumerate(results):
                key = (r["source"], r["heading"], r["text"][:80])
                rrf[key] = rrf.get(key, 0.0) + weight / (60 + rank)
                order.setdefault(key, r)
        ranked = sorted(rrf.items(), key=lambda kv: kv[1], reverse=True)[:k]
        out = []
        for (key, score) in ranked:
            r = dict(order[key])
            r["score"] = round(float(score), 4)
            out.append(r)
        return out


# ---------------- 自动选择 ----------------

def _load_embedder_for_index(base_dir):
    """按 vector_index.json 的记录重建建索引时用的 embedder。"""
    meta_path = base_dir / "vector_index.json"
    if not meta_path.exists():
        return None, "chroma-default"
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    name = meta.get("embedder", "chroma-default")
    if name.startswith("local:"):
        from embeddings import LocalChineseEmbedder

        return LocalChineseEmbedder(), name
    if name.startswith("siliconflow:"):
        from embeddings import SiliconFlowEmbedder
        import os

        key = os.environ.get("SILICONFLOW_API_KEY", "").strip()
        if not key:
            raise RuntimeError(
                "索引是用 SiliconFlow bge-m3 建的，但现在没有 SILICONFLOW_API_KEY，"
                "查和建必须用同一个 embedding 模型。请在 .env 里填 key，"
                "或重新运行 python ingest.py 用本机模型重建索引。"
            )
        return SiliconFlowEmbedder(key), name
    return None, "chroma-default"


def available_backends():
    """返回本机可用的后端列表（按优先顺序）。"""
    backends = []
    try:
        import chromadb  # noqa: F401
        backends.append("chroma")
    except Exception:
        pass
    try:
        import sklearn  # noqa: F401
        backends.append("tfidf")
    except Exception:
        pass
    return backends


def get_retriever(base_dir, chroma_weight=2.0, tfidf_weight=1.0):
    """按已建好的索引选择检索器：优先 Chroma，否则 TF-IDF。"""
    base_dir = Path(base_dir)
    has_chroma = (base_dir / "chroma_db").exists()
    has_tfidf = (base_dir / "tfidf_index.json").exists()
    if has_chroma and has_tfidf:
        embedder, _ = _load_embedder_for_index(base_dir)
        return "hybrid", HybridRetriever(
            ChromaRetriever(base_dir / "chroma_db", embedder=embedder),
            TfidfRetriever(base_dir / "tfidf_index.json").load(),
            chroma_weight=chroma_weight,
            tfidf_weight=tfidf_weight,
        )
    if has_chroma:
        embedder, _ = _load_embedder_for_index(base_dir)
        return "chroma", ChromaRetriever(base_dir / "chroma_db", embedder=embedder)
    if has_tfidf:
        return "tfidf", TfidfRetriever(base_dir / "tfidf_index.json").load()
    raise FileNotFoundError(
        "没有找到已建好的索引，请先运行 python ingest.py"
    )


def build_index(base_dir, chunks, prefer="chroma", embedder=None, embedder_name=""):
    """建索引。默认两套都建（Chroma 向量 + TF-IDF），查询时混合检索；
    Chroma 不可用时只建 TF-IDF 并明确说明。"""
    base_dir = Path(base_dir)
    tried = []
    built = []
    if prefer == "chroma":
        try:
            n = ChromaRetriever(base_dir / "chroma_db", embedder=embedder).build(chunks)
            built.append("chroma")
            (base_dir / "vector_index.json").write_text(
                json.dumps(
                    {"embedder": embedder_name or "chroma-default", "chunks": n},
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        except Exception as e:
            tried.append(f"chroma 失败：{e}")
    try:
        TfidfRetriever(base_dir / "tfidf_index.json").build(chunks)
        built.append("tfidf")
    except Exception as e:
        tried.append(f"tfidf 失败：{e}")
    if not built:
        raise RuntimeError("建索引全部失败：\n" + "\n".join(tried))
    if built == ["chroma", "tfidf"]:
        return "hybrid", len(chunks)
    return built[0], len(chunks)
