# 作品集知识库问答 · RAG

用我自己的项目文档做检索增强问答（RAG）：先从我自己的作品集文档里检索出最相关的段落，再让大模型根据这些段落回答；没有模型 key 时只展示检索到的原文，不编造答案。

学校项目，未上线，未部署。

## RAG 一句话

**先检索、再生成**：问题进来，先去知识库里找出最相关的几段原文（检索），再把这些原文连同问题一起交给大模型，让它只根据原文回答（生成）。模型不知道的东西不靠它猜，答案有据可查，每条回答都能追溯到来源文档。

```text
问题
  -> 切块 + 建索引（ingest.py，只做一次）
  -> 检索 top-k 相关文本块（retriever.py：中文向量 + TF-IDF 混合）
  -> 把文本块拼进提示词，调 Qwen 生成回答（llm.py）
  -> 返回回答 + 来源文件
```

## 知识库是什么

`docs/` 下 11 篇文档，全部是我自己作品集仓库里的原文复制过来的：

| 文档 | 来源 |
| --- | --- |
| portfolio-readme.md | 作品集首页 README |
| amazon-agent.md | 亚马逊 AI Agent 说明 |
| amazon-commands.md | 亚马逊 Agent 12 个子命令清单（每条命令一段，方便检索） |
| wine-classification.md | 葡萄酒分类分析说明 |
| music-app.md | 音乐小程序说明 |
| wine-backend.md | 葡萄酒后端服务说明 |
| mini-cooking-game.md | 做饭小游戏说明 |
| game-teardowns.md | 游戏拆解总说明 |
| teardown-overcooked.md / teardown-honor-of-kings.md / teardown-genshin-impact.md | 三篇游戏拆解 |

## 流水线怎么做的（没有用 LangChain，全部是直白的 Python）

1. **切块**（`chunking.py`）：按 Markdown 标题切段，再切成约 400 字、重叠 80 字的块；每个块前面加上 `[中文项目名 / 标题]`，方便按中文项目名检索。**表格按行拆块**：Markdown 表格的每一行单独成块并带上表头，否则整张表切成一块时检索排得很靠后。共 155 个块。
2. **向量 embedding**（`embeddings.py`）：默认**本机中文模型 BAAI/bge-small-zh-v1.5**（中文训练，24M 参数，fastembed + ONNX 本地跑，不用联网、不用 key）；`EMBEDDING_PROVIDER=siliconflow` 时改用 SiliconFlow 的 **BAAI/bge-m3**（需要 key，见下）。建索引时把用的模型写进 `vector_index.json`，查询时按记录重建同一个模型——查和建必须用同一个 embedding 模型，否则向量不在一个空间里。
3. **建索引**（`ingest.py` + `retriever.py`）：两套索引一起建——ChromaDB 向量库（块以向量存进 `chroma_db/`）和 scikit-learn TF-IDF（`char_wb` 字词 n-gram，索引存为 `tfidf_index.json`）。
4. **检索**（`retriever.py` 的 `HybridRetriever`）：两路同时查，用倒数排名融合（RRF）合并，权重是向量 2.0、TF-IDF 1.0（实测定的，见下表）。
5. **生成**（`llm.py`）：调 SiliconFlow 的 Qwen（`Qwen/Qwen3-8B`，可用 `SILICONFLOW_MODEL` 环境变量换模型），提示词里明确要求“只能根据提供的资料回答，资料里没有就直说不知道”。
6. **没 key 也能用**：`ask.py` 和网页版在没有 key 时进入“只检索”模式，返回最相关的原文段落并明确提示，而不是编一个答案。

## 中文检索加强：换了 embedding 模型（实测对比）

第一版用 ChromaDB 默认的 all-MiniLM-L6-v2（英文训练），中文检索很弱，才加了 TF-IDF 兜底。这次把向量换成中文训练的 bge-small-zh-v1.5，又把子命令表按行拆块、补了一份子命令清单文档。评估用 `python eval.py`（6 道中文题，两个指标：文档命中@1、答案块召回@8——只看文档命中不够，答案块没进前 8，模型还是答不出来）。

| 检索方式 | 改前（all-MiniLM） | 改后（bge-small-zh-v1.5） |
| --- | --- | --- |
| 向量单路：文档命中@1 | 4/6 | **6/6** |
| 向量单路：答案块召回@8 | 2/6 | **6/6** |
| 混合检索（向量 2.0 / TF-IDF 1.0）：文档命中@1 | 5/6 | **6/6** |
| 混合检索：答案块召回@8 | 3/6 | **6/6** |

权重也实测过：向量 1.0 / TF-IDF 1.0 也是 6/6，但向量 1.0 / TF-IDF 2.0（TF-IDF 为主）掉到 4/6——中文向量变强之后就该让向量带头，所以默认权重定为向量 2.0、TF-IDF 1.0。

诚实说明：测试集只有 6 道题，6/6 不等于“所有问题都行”，只是说明这 6 道题上中文向量确实比英文向量强得多。`eval.py` 在仓库里，可以自己加题再测。

## 免费 key 怎么拿（key 绝不能提交到仓库）

**先说最重要的一句：key 只能放在本地 `.env` 文件或环境变量里，绝不能写进代码、README 或提交记录。这个仓库是公开的，key 一旦提交，任何人都能拿去盗用，几分钟就可能被刷爆额度。** `.env` 已经在 `.gitignore` 里，`.env.example` 只有变量名、没有真值，照着它复制一份填自己的 key 就行。

**最省事的一条路——复用你已有的 key：** 亚马逊 Agent 项目在用的那把 SiliconFlow key（存在你自己 Windows 电脑的 `.env` 文件里）直接复用，不用新注册、不用花钱。同一把 key 能调 Qwen3-8B 生成（免费模型），也能调 BAAI/bge-m3 做 embedding（SiliconFlow 定价页上 bge-m3 列为免费模型，Pro 版才收费；免费模型有固定限速，够个人项目用）。用法：把 key 填进本项目的 `.env`（`SILICONFLOW_API_KEY=...`），生成和 SiliconFlow embedding 都走这把 key。

如果没有 key、想新拿一把免费的（2026 年 12 月查到的情况，免费额度经常变，以官网页面为准）：

| 渠道 | 免费内容 | 怎么拿 | 注意 |
| --- | --- | --- | --- |
| **SiliconFlow**（推荐，本项目直接支持） | 部分模型免费调用，如 Qwen3-8B、bge-m3；新用户有一次性赠金（国内站约 ¥14–16，国际站 $1） | 注册 https://siliconflow.cn（国内站）或国际站，控制台创建 API key | 国内站用免费模型需要实名认证；免费模型限速固定 |
| **Groq**（只做生成，没接 embedding） | gpt-oss-120b 等模型免费：30 次/分钟、1000 次/天、20 万 token/天，不用绑卡 | 注册 https://console.groq.com ，API Keys 里创建 | 本项目没接 Groq，想用要改 `llm.py` 的接口地址和模型名 |
| **OpenRouter**（只做生成，没接 embedding） | 模型名带 `:free` 的免费：20 次/分钟、50 次/天（充过 $10 后 1000 次/天） | 注册 https://openrouter.ai ，Keys 里创建 | 免费列表经常变，选模型时看 `:free` 后缀；同样要改 `llm.py` 才能接 |

本项目只接了 SiliconFlow 的生成和 embedding，Groq / OpenRouter 列出来是给你以后换生成模型多个选择，不是已经接好的功能。

## 怎么运行

```bash
# 1. 装依赖（建议先建虚拟环境）
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 配 key（可选，不配也能用只检索模式）
cp .env.example .env        # 然后用编辑器打开 .env，填 SILICONFLOW_API_KEY
# 最省事：填亚马逊 Agent 项目在用的那把 SiliconFlow key

# 3. 建索引（第一次必须跑；本机中文模型首次运行会下载约 100MB 模型文件）
python ingest.py
# 想用 SiliconFlow bge-m3 做 embedding：python ingest.py --embeddings siliconflow

# 4a. 命令行提问
python ask.py "葡萄酒分类用了什么模型？"

# 4b. 网页版提问
python app.py
# 打开 http://127.0.0.1:5000

# 5. 测检索效果（6 道中文题）
python eval.py
python eval.py --vector-only   # 只看向量一路
```

注意：
- `ingest.py` 运行时如果下载模型失败，先检查网络；本机代理环境下 huggingface_hub 会被 `NO_PROXY` 里的 IPv6 写法（如 `[::1]`）搞崩，`embeddings.py` 里已经自动处理了（去掉带方括号的条目）。
- 换了 embedding 提供方后要重新跑 `python ingest.py`，查和建必须用同一个模型。

## 试过的问题（实测结果，不是猜的）

环境：Python 3.12.3，chromadb 1.5.9，fastembed（bge-small-zh-v1.5），scikit-learn（TF-IDF），无模型 key（只检索模式）。

| 问题 | 检索结果（改后，混合检索） |
| --- | --- |
| 葡萄酒分类用了什么模型？ | 第 1 名 wine-classification.md，答案块（含随机森林）在前 8 名内 |
| 音乐小程序有什么功能？ | 第 1 名 portfolio-readme.md（首页里有同一节），答案块（含收藏）在前 8 名内 |
| 亚马逊 Agent 有哪些子命令？ | 第 1 名 amazon-commands.md，答案块（含 batch report）在前 8 名内 |
| 葡萄酒后端服务是怎么做的？ | 第 1 名 wine-backend.md，答案块（含 /predict）在前 8 名内 |
| 做饭小游戏怎么玩？有几道菜？ | 第 1 名 mini-cooking-game.md，答案块（含番茄鸡蛋面）在前 8 名内 |
| 原神的抽卡机制是怎样的？ | 第 1 名 teardown-genshin-impact.md，答案块（含保底）在前 8 名内 |

结论：**6 道题文档命中和答案块召回都是 6/6**（见上一节对比表）。

## 诚实的局限

- **语料很小**：只有 11 篇文档、155 个块，问作品集之外的问题答不出来，这是设计如此，不是 bug。
- **生成（Generate）没实测过**：本机没有可用的模型 key，`ask.py` 和网页版只验证了检索部分；调 Qwen 生成回答的代码写好了，但没跑通过一次完整的生成。拿到 key 后自己跑 `python ask.py "问题"` 验证。
- **SiliconFlow bge-m3 路线也没实测过**：`--embeddings siliconflow` 的代码写好了，但本机没有 key，没调通过一次真实接口；默认的本机 bge-small-zh-v1.5 路线是实测过的。
- **测试集只有 6 道题**：6/6 说明这 6 道题变好了，不代表所有中文问题都行；`eval.py` 可以自己加题。
- **没有微调、没有 LangChain**：编排逻辑就是这几个 Python 文件，面试时照实说；RAG 和微调是两回事，这个项目没有做任何微调。
- **只在本地跑通过**：命令行和网页版都在本机验证过，没有部署，没有在手机/微信里测过。

## 文件说明

| 文件 | 作用 |
| --- | --- |
| `chunking.py` | 按标题切块（400 字/重叠 80 字，加中文项目名前缀）；表格按行拆块 |
| `embeddings.py` | 向量 embedding 提供方：本机 bge-small-zh-v1.5（默认）或 SiliconFlow bge-m3 |
| `config.py` | 读本地 `.env`（只补充环境变量里没有的，.env 不提交） |
| `retriever.py` | Chroma 向量检索、TF-IDF 检索、混合检索（RRF）；记录建索引用的 embedding 模型 |
| `llm.py` | 调 SiliconFlow Qwen 生成回答（无 key 返回 None，走只检索模式） |
| `ingest.py` | 建索引：`python ingest.py`（`--embeddings siliconflow` 换 bge-m3） |
| `eval.py` | 检索评估：`python eval.py`（6 道中文题，文档命中@1 + 答案块召回@8） |
| `ask.py` | 命令行问答：`python ask.py "问题"` |
| `app.py` + `templates/index.html` | 网页版问答：`python app.py` |
| `docs/` | 知识库原文（11 篇，复制自我自己的作品集仓库） |
| `.env.example` | key 配置模板（只有变量名，没有真值；复制成 `.env` 后填） |
| `requirements.txt` / `.gitignore` | 依赖；`chroma_db/`、`.env` 等生成文件不提交 |

源码：https://github.com/Justjy-byte/portfolio/tree/master/projects/rag-knowledge-base
