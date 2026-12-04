"""建索引：python ingest.py [--backend chroma|tfidf]

把 docs/ 下的 Markdown 切块后写入检索索引。
默认优先 ChromaDB；Chroma 不可用时自动回落 TF-IDF，
并在终端明确打印最终用的是哪一套。
"""

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from chunking import chunk_docs
from retriever import available_backends, build_index


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--backend", default="chroma", choices=["chroma", "tfidf"])
    args = parser.parse_args()

    print("本机可用检索后端：", available_backends())
    chunks = chunk_docs(BASE_DIR / "docs")
    print(f"文档块总数: {len(chunks)}")
    backend, n = build_index(BASE_DIR, chunks, prefer=args.backend)
    print(f"索引建成：后端={backend}，块数={n}")
    if backend == "tfidf":
        print("注意：当前用的是 TF-IDF 检索（关键词匹配），不是神经网络向量 embedding。")
    print("下一步：python ask.py \"你的问题\"")


if __name__ == "__main__":
    main()
