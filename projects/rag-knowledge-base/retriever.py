"""检索层：ChromaDB（向量）为主，TF-IDF 为兜底。

为什么有两套：
- 首选 ChromaDB + 默认本地 embedding 模型（all-MiniLM-L6-v2，
  通过 ONNX 在本地跑，不用把文本发给任何外部 embedding 服务）。
  块以向量存进 chroma_db/，查询时按向量相似度取 top-k。
- 如果本机装不上 Chroma（或模型下载失败），用 scikit-learn 的
  TF-IDF + 余弦相似度做检索，索引存为 tfidf_index.json。
  TF-IDF 不是神经网络 embedding，README 里会如实说明，
  绝不把 TF-IDF 说成向量 embedding。

两个后端对外接口完全一样：build(chunks) 建索引，search(query, k)
返回 [{text, source, heading, score}]。
"""

import json
import math
from pathlib import Path

COLLECTION_NAME = "project-docs"


# ---------------- TF-IDF 兜底 ----------------

class TfidfRetriever:
    def __init__(self, index_path):
        self.index_path = Path(index_path)

    def build(self, chunks):
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.metrics.pairwise import cosine_similarity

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


# ---------------- ChromaDB 向量 ----------------

class ChromaRetriever:
    def __init__(self, persist_dir):
        self.persist_dir = Path(persist_dir)

    def build(self, chunks):
        import chromadb

        client = chromadb.PersistentClient(path=str(self.persist_dir))
        try:
            client.delete_collection(COLLECTION_NAME)
        except Exception:
            pass
        coll = client.get_or_create_collection(COLLECTION_NAME)
        coll.add(
            ids=[f"chunk-{i}" for i in range(len(chunks))],
            documents=[c["text"] for c in chunks],
            metadatas=[{"source": c["source"], "heading": c["heading"]} for c in chunks],
        )
        return len(chunks)

    def search(self, query, k=5):
        import chromadb

        client = chromadb.PersistentClient(path=str(self.persist_dir))
        coll = client.get_collection(COLLECTION_NAME)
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
    """同时查 Chroma 和 TF-IDF，用倒数排名融合（RRF, k=60）合并结果。

    原因：Chroma 默认 embedding 模型是英文训练的 all-MiniLM-L6-v2，
    对中文区分度弱；TF-IDF（char_wb 字词 n-gram）对中文关键词匹配强。
    实测三道题：单用 Chroma 只对 1 道，混合后 3 道都命中正确文档，
    所以 TF-IDF 权重给 2.0、Chroma 给 1.0。分数只用于排序展示，不代表置信度。
    """

    def __init__(self, chroma, tfidf):
        self.chroma = chroma
        self.tfidf = tfidf

    def search(self, query, k=5):
        rrf = {}
        order = {}
        for weight, retr in ((1.0, self.chroma), (2.0, self.tfidf)):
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


def get_retriever(base_dir):
    """按已建好的索引选择检索器：优先 Chroma，否则 TF-IDF。"""
    base_dir = Path(base_dir)
    has_chroma = (base_dir / "chroma_db").exists()
    has_tfidf = (base_dir / "tfidf_index.json").exists()
    if has_chroma and has_tfidf:
        return "hybrid", HybridRetriever(
            ChromaRetriever(base_dir / "chroma_db"),
            TfidfRetriever(base_dir / "tfidf_index.json").load(),
        )
    if has_chroma:
        return "chroma", ChromaRetriever(base_dir / "chroma_db")
    if has_tfidf:
        return "tfidf", TfidfRetriever(base_dir / "tfidf_index.json").load()
    raise FileNotFoundError(
        "没有找到已建好的索引，请先运行 python ingest.py"
    )


def build_index(base_dir, chunks, prefer="chroma"):
    """建索引。默认两套都建（Chroma 向量 + TF-IDF），查询时混合检索；
    Chroma 不可用时只建 TF-IDF 并明确说明。"""
    base_dir = Path(base_dir)
    tried = []
    built = []
    if prefer == "chroma":
        try:
            n = ChromaRetriever(base_dir / "chroma_db").build(chunks)
            built.append("chroma")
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
