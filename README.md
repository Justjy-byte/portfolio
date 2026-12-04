# 作品集知识库问答 · RAG

用我自己的项目文档做检索增强问答（RAG）：先从我自己的作品集文档里检索出最相关的段落，再让大模型根据这些段落回答；没有模型 key 时只展示检索到的原文，不编造答案。

学校项目，未上线，未部署。

## RAG 一句话

**先检索、再生成**：问题进来，先去知识库里找出最相关的几段原文（检索），再把这些原文连同问题一起交给大模型，让它只根据原文回答（生成）。模型不知道的东西不靠它猜，答案有据可查，每条回答都能追溯到来源文档。

```text
问题
  -> 切块 + 建索引（ingest.py，只做一次）
  -> 检索 top-k 相关文本块（retriever.py）
  -> 把文本块拼进提示词，调 Qwen 生成回答（llm.py）
  -> 返回回答 + 来源文件
```

## 知识库是什么

`docs/` 下 10 篇文档，全部是我自己作品集仓库里的原文复制过来的：

| 文档 | 来源 |
| --- | --- |
| portfolio-readme.md | 作品集首页 README |
| amazon-agent.md | 亚马逊 AI Agent 说明 |
| wine-classification.md | 葡萄酒分类分析说明 |
| music-app.md | 音乐小程序说明 |
| wine-backend.md | 葡萄酒后端服务说明 |
| mini-cooking-game.md | 做饭小游戏说明 |
| game-teardowns.md | 游戏拆解总说明 |
| teardown-overcooked.md / teardown-honor-of-kings.md / teardown-genshin-impact.md | 三篇游戏拆解 |

## 流水线怎么做的（没有用 LangChain，全部是直白的 Python）

1. **切块**（`chunking.py`）：按 Markdown 标题切段，再切成约 400 字、重叠 80 字的块；每个块前面加上 `[中文项目名 / 标题]`，方便按中文项目名检索。共 106 个块。
2. **建索引**（`ingest.py` + `retriever.py`）：两套索引一起建——
   - **ChromaDB**：向量库，默认本地 embedding 模型 all-MiniLM-L6-v2（ONNX 本地运行），块以向量存进 `chroma_db/`；
   - **TF-IDF**：scikit-learn，`char_wb` 字词 n-gram（中文没有空格分词，词级 TF-IDF 几乎无法匹配），索引存为 `tfidf_index.json`。
3. **检索**（`retriever.py` 的 `HybridRetriever`）：两路同时查，用倒数排名融合（RRF）合并。TF-IDF 权重 2.0、Chroma 权重 1.0——因为实测发现 Chroma 的默认 embedding 模型是英文训练的，对中文区分度弱，单用它 3 道测试题只对 1 道；混合后 3 道都命中正确文档。分数只用于排序，不代表置信度。
4. **生成**（`llm.py`）：调 SiliconFlow 的 Qwen（`Qwen/Qwen3-8B`，可用 `SILICONFLOW_MODEL` 环境变量换模型），提示词里明确要求“只能根据提供的资料回答，资料里没有就直说不知道”。API key 只从环境变量 `SILICONFLOW_API_KEY` 读，代码里没有任何 key，也不读任何本地 `.env` 文件。
5. **没 key 也能用**：`ask.py` 和网页版在没有 key 时进入“只检索”模式，返回最相关的原文段落并明确提示，而不是编一个答案。

## 怎么运行

```bash
# 1. 装依赖（建议先建虚拟环境）
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 建索引（第一次必须跑；Chroma 首次运行会下载 embedding 模型，约 80MB）
python ingest.py

# 3a. 命令行提问
python ask.py "葡萄酒分类用了什么模型？"

# 3b. 网页版提问
python app.py
# 打开 http://127.0.0.1:5000
```

配置大模型 key（可选，不配也能用只检索模式）：

```bash
export SILICONFLOW_API_KEY="你的 key"   # Windows: set SILICONFLOW_API_KEY=你的 key
python ask.py "葡萄酒分类用了什么模型？"
```

注意：Chroma 首次下载模型走的是 `https://chroma-onnx-models.s3.amazonaws.com`；如果下载失败，`ingest.py` 会自动只建 TF-IDF 索引并明确打印出来，问答仍可正常工作（只是少了向量一路）。

## 试过的问题（实测结果，不是猜的）

环境：Python 3.12.3，chromadb 1.5.9，scikit-learn（TF-IDF），无模型 key（只检索模式）。

| 问题 | 检索结果 |
| --- | --- |
| 葡萄酒分类用了什么模型？ | 前 3 名全是 wine-classification.md；写明 SVM / 决策树 / 随机森林的“算法对比”块在前 8 名内 |
| 音乐小程序有什么功能？ | 第 1 名是作品集 README 里的音乐小程序小节，第 2、3 名是 music-app.md；写明播放/收藏/搜索的“这一版改了什么”块在前 8 名内 |
| 亚马逊 Agent 有哪些子命令？ | 前 12 名全是 amazon-agent.md；“一句话讲解”块写明共 12 个子命令 |

结论：**3 道题都在第 1 名命中正确的文档**。默认取前 8 个块（语料只有 106 个块，取 8 个成本很低），Q1、Q2 的答案关键块都在前 8 名内。

## 诚实的局限

- **语料很小**：只有 10 篇文档、106 个块，问作品集之外的问题答不出来，这是设计如此，不是 bug。
- **Q3 的完整子命令表排得靠后**：亚马逊 Agent 的 12 个子命令清单是一个 Markdown 大表格，表格式文本和中文提问的词很难对上号，那几块在检索里排到 20 名开外。前 8 名能答出“共 12 个子命令”和大部分命令名，但要完整列出 12 个需要把表格按行拆成独立块，或另加一份子命令清单文档——这是下一步可做的改进。
- **Chroma 默认 embedding 模型对中文弱**：这是实测结论（单用 Chroma 3 道题只对 1 道），所以本项目用混合检索兜底；换中文 embedding 模型是另一个可做的改进。
- **没有微调、没有 LangChain**：编排逻辑就是这几个 Python 文件，面试时照实说；RAG 和微调是两回事，这个项目没有做任何微调。
- **只在本地跑通过**：命令行和网页版都在本机验证过，没有部署，没有在手机/微信里测过。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `chunking.py` | 按标题切块（400 字/重叠 80 字，加中文项目名前缀） |
| `retriever.py` | Chroma 向量检索、TF-IDF 检索、混合检索（RRF） |
| `llm.py` | 调 SiliconFlow Qwen 生成回答（无 key 返回 None） |
| `ingest.py` | 建索引：`python ingest.py` |
| `ask.py` | 命令行问答：`python ask.py "问题"` |
| `app.py` + `templates/index.html` | 网页版问答：`python app.py` |
| `docs/` | 知识库原文（10 篇，复制自我自己的作品集仓库） |
| `requirements.txt` / `.gitignore` | 依赖；`chroma_db/` 等生成文件不提交 |

源码：https://github.com/Justjy-byte/portfolio/tree/master/projects/rag-knowledge-base
