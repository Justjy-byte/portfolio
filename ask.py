"""问答入口：python ask.py "你的问题" [--k 5]

流程（RAG 的标准三步）：
1. 检索：从索引里取与问题最相关的 top-k 个文本块；
2. 生成：如果设置了 SILICONFLOW_API_KEY，调 Qwen 根据这些块回答；
   没设置 key 时不伪造答案，只展示检索到的原文段落。
3. 展示：回答 + 每块的来源文件和标题。
"""

import argparse
import json
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from llm import generate
from retriever import get_retriever


def answer(question, k=8):
    backend, retriever = get_retriever(BASE_DIR)
    passages = retriever.search(question, k=k)
    text = generate(question, passages)
    return {
        "question": question,
        "backend": backend,
        "mode": "rag" if text is not None else "retrieval-only",
        "answer": text,
        "passages": passages,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("question")
    parser.add_argument("--k", type=int, default=8)
    parser.add_argument("--json", action="store_true", help="输出 JSON 而不是易读文本")
    args = parser.parse_args()

    result = answer(args.question, k=args.k)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    print(f"检索后端：{result['backend']}，模式：{result['mode']}")
    print()
    if result["answer"]:
        print("回答：")
        print(result["answer"])
    else:
        print("未设置 SILICONFLOW_API_KEY，进入“只检索”模式：")
        print("下面是与问题最相关的原文段落（未经过模型生成，请以原文为准）：")
    print()
    print("检索到的资料：")
    for i, p in enumerate(result["passages"], 1):
        print(f"  [{i}] {p['source']} / {p['heading']}（相似度 {p['score']}）")
        print(f"      {p['text'][:150]}...")


if __name__ == "__main__":
    main()
