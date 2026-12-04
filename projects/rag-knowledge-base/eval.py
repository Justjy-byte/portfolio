"""检索效果评估：python eval.py

6 道中文测试题，每道题有两个指标：
- 文档命中@1：第 1 名是不是正确来源文档；
- 答案块召回@8：前 8 名里有没有包含答案关键信息的块。
  只看文档命中不够——文档对了、答案块没进来，模型还是答不出来，
  所以答案块召回才是 RAG 真正要看的指标。

用法：
  python eval.py                  # 测混合检索（默认权重）
  python eval.py --vector-only    # 只测向量一路（看 embedding 本身强不强）
  python eval.py --tfidf-only     # 只测 TF-IDF 一路
  python eval.py --weights 2 1    # 混合权重：向量 2.0、TF-IDF 1.0
"""

import argparse
import sys
from pathlib import Path

BASE_DIR = Path(__file__).parent
sys.path.insert(0, str(BASE_DIR))

from retriever import ChromaRetriever, TfidfRetriever, get_retriever

# (问题, 正确来源文档（可多个）, 答案块里必须出现的关键词)
QUESTIONS = [
    ("葡萄酒分类用了什么模型？", ["wine-classification.md"], "随机森林"),
    ("音乐小程序有什么功能？", ["music-app.md", "portfolio-readme.md"], "收藏"),
    ("亚马逊 Agent 有哪些子命令？", ["amazon-agent.md", "amazon-commands.md"], "batch report"),
    ("葡萄酒后端服务是怎么做的？", ["wine-backend.md"], "/predict"),
    ("做饭小游戏怎么玩？有几道菜？", ["mini-cooking-game.md"], "番茄鸡蛋面"),
    ("原神的抽卡机制是怎样的？", ["teardown-genshin-impact.md"], "保底"),
]


def run(name, retr):
    doc_hit = chunk_hit = 0
    print(f"== {name} ==")
    for q, exp, kw in QUESTIONS:
        res = retr.search(q, k=8)
        d = bool(res) and res[0]["source"] in exp
        c = any(kw in p["text"] for p in res)
        doc_hit += d
        chunk_hit += c
        print(f"  {'OK  ' if d else 'MISS'} 文档第1名={res[0]['source'] if res else None}"
              f"  {'OK  ' if c else 'MISS'} 答案块含“{kw}”  q={q}")
    print(f"  文档命中@1: {doc_hit}/{len(QUESTIONS)}"
          f"   答案块召回@8: {chunk_hit}/{len(QUESTIONS)}")
    return doc_hit, chunk_hit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--vector-only", action="store_true")
    parser.add_argument("--tfidf-only", action="store_true")
    parser.add_argument("--weights", type=float, nargs=2, default=[2.0, 1.0])
    args = parser.parse_args()

    if args.vector_only:
        from retriever import _load_embedder_for_index

        embedder, name = _load_embedder_for_index(BASE_DIR)
        print(f"向量模型：{name}")
        run("向量 only", ChromaRetriever(BASE_DIR / "chroma_db", embedder=embedder))
    elif args.tfidf_only:
        run("TF-IDF only", TfidfRetriever(BASE_DIR / "tfidf_index.json").load())
    else:
        backend, retr = get_retriever(
            BASE_DIR, chroma_weight=args.weights[0], tfidf_weight=args.weights[1]
        )
        print(f"后端：{backend}，权重 向量={args.weights[0]} / TF-IDF={args.weights[1]}")
        run("混合检索", retr)


if __name__ == "__main__":
    main()
