"""建索引：python ingest.py [--backend chroma|tfidf] [--embeddings local|siliconflow]

把 docs/ 下的 Markdown 切块后写入检索索引。
默认优先 ChromaDB；Chroma 不可用时自动回落 TF-IDF，
并在终端明确打印最终用的是哪一套、哪个 embedding 模型。

向量 embedding：默认本机中文模型 BAAI/bge-small-zh-v1.5
（fastembed + ONNX，第一次运行会下载约 100MB 模型文件）；
--embeddings siliconflow 时改用 SiliconFlow 的 BAAI/bge-m3，
需要 SILICONFLOW_API_KEY（见 .env.example）。
"""

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from config import load_dotenv

load_dotenv()

from chunking import chunk_docs
from retriever import available_backends, build_index


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", default="chroma", choices=["chroma", "tfidf"])
    parser.add_argument("--embeddings", default="local", choices=["local", "siliconflow"])
    args = parser.parse_args()

    print("本机可用检索后端：", available_backends())
    chunks = chunk_docs(BASE_DIR / "docs")
    print(f"文档块总数: {len(chunks)}")

    embedder = None
    embedder_name = "chroma-default"
    if args.backend == "chroma":
        import os

        os.environ["EMBEDDING_PROVIDER"] = args.embeddings
        from embeddings import get_embedder

        embedder, embedder_name = get_embedder()
        print(f"向量 embedding：{embedder_name}")

    backend, n = build_index(
        BASE_DIR, chunks, prefer=args.backend,
        embedder=embedder, embedder_name=embedder_name,
    )
    print(f"索引建成：后端={backend}，块数={n}")
    if backend == "tfidf":
        print("注意：当前用的是 TF-IDF 检索（关键词匹配），不是神经网络向量 embedding。")
    print("下一步：python eval.py（测检索效果）或 python ask.py \"你的问题\"")


if __name__ == "__main__":
    main()
