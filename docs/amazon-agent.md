# 跨境电商 AI Agent / Amazon AI Agent

面向亚马逊跨境卖家的命令行 AI 助手。把商品图片分析、Listing 生成与优化、评论分析、FBA 利润计算、关键词研究、竞品分析和市场趋势这几件卖家日常要做的事，收进一个 Python 脚本里，用一条命令调用。

> 项目性质：学校项目，未上线，未接入真实店铺和真实销售数据。代码公开在 [projects/amazon-agent](https://github.com/Justjy-byte/portfolio/tree/master/projects/amazon-agent)，本说明与 `scripts/amz.py` 的实际实现一一对应。

## 功能总览

工具共有 12 个子命令：

| 命令 | 做什么 | 实现方式 |
| --- | --- | --- |
| `image analyze` | 分析商品图：品类、材质、颜色、包装文字、卖点、受众、图片质量 | 视觉模型调用 |
| `listing generate` | 从图片或文字描述生成完整 Listing，中英双语输出 | 先识图提取信息，再由模型生成 |
| `listing optimize` | 审计现有 Listing，给出优化后的标题、五点、描述和关键词缺口 | 模型调用 |
| `listing translate` | 把 Listing 翻译到其他站点语言 | 模型调用 |
| `review analyze` | 分析评论：好评/差评比例、优缺点、困惑点、质量问题、改进建议 | 模型调用 |
| `profit calc` | 计算 FBA 净利润、利润率和 ROI，输出成本明细 | 本地计算，不调用模型 |
| `keywords research` | 生成关键词策略：高流量词、长尾词、后台搜索词、广告词 | 模型调用 |
| `compete analyze` | 对比两张竞品图，给出对比表、各自优劣和建议 | 视觉模型 + 模型汇总 |
| `market trends` | 按类目生成市场趋势分析框架 | 模型调用 |
| `batch images` | 批量分析一个文件夹里的商品图，结果存为 JSON | 循环调用视觉模型 |
| `batch listings` | 批量为一个文件夹的商品图生成 Listing，结果存为 JSON | 循环调用识图 + 生成 |
| `batch report` | 批量生成分析 + Listing 报告，同时输出 JSON 和 Markdown | 循环调用视觉模型 + 模型 |

需要提醒的是：`keywords research` 和 `market trends` 的结果是模型根据提示词生成的分析，不是来自亚马逊后台、广告报表或第三方数据平台的真实市场数据，只能当作选品和文案的思路参考，不能当作真实销量或搜索量使用。

## 工作原理

```text
用户命令
  -> argparse 解析命令和参数（scripts/amz.py 的 main 函数）
  -> 按 (命令, 子命令) 分发到对应的处理函数
  -> 图片类任务走 call_vision：图片读入后做 Base64 编码，随提示词一起发送
  -> 文字类任务走 call_llm：把结构化提示词作为消息发送
  -> 通过 urllib.request 调用 SiliconFlow 的 Chat Completions 接口
  -> 模型 Qwen/Qwen3-VL-8B-Instruct 返回结果，打印到终端或写入文件
  -> profit calc 是例外：由本地的 FBAProfit 数据类直接算，不联网
```

每个功能对应一段写好的结构化提示词模板。例如 Listing 生成要求模型按固定结构输出：200 字符以内的标题、5 条五点描述、产品描述、后台搜索词、A+ 内容建议和前 10 个关键词；评论分析要求按情感比例、前 5 个优点、前 5 个缺点、用户困惑点、质量问题、功能诉求和 Listing 改进建议分项输出。固定输出结构，是为了让结果能直接被卖家拿去用，而不是一段散乱的回答。

批量处理会在每张图之间按 `--delay` 设置停顿（默认 1–2 秒），避免连续请求过快，最后把全部结果汇总成一个 JSON 文件，`batch report` 还会额外生成一份 Markdown 报告。

## 技术栈

- 语言：Python 3，单个文件 `scripts/amz.py`（约 17 KB）
- 模型：Qwen3-VL，具体型号为 `Qwen/Qwen3-VL-8B-Instruct`，通过 [SiliconFlow](https://api.siliconflow.cn/v1/chat/completions) 的接口调用
- 命令行：Python 标准库 `argparse` 做多级子命令解析
- 网络与数据：只用标准库 —— `urllib.request` 发请求，`base64` 编码图片，`json` 处理请求与批量结果，`dataclasses` 建模利润计算
- 依赖：无第三方依赖，不需要 `pip install` 任何包
- 配套文件：`SKILL.md` 是这个工具的技能说明文件，描述了触发场景、命令清单和典型工作流；`agents/openai.yaml` 是代理配置文件

### 本项目没有使用的技术

为了避免误解，这里明确列出代码里没有的东西：

- 没有使用 LangChain 或其他 Agent 框架，流程分发是手写的字典映射
- 没有使用向量数据库，没有 Chroma，也没有 RAG 检索增强 —— 没有商品资料库，生成内容全部来自提示词和模型本身
- 没有做 LoRA 或任何模型微调，调用的是官方发布的通用模型
- 没有 10 万条级别的数据集，没有训练和评测环节，也没有准确率指标
- 没有数据库、没有 Web 界面、没有用户系统

后续如果要往这些方向扩展，路线写在文末的「后续改进」里，那是计划，不是现状。

## 快速开始

### 1. 准备

- 本机装有 Python 3
- 一个 SiliconFlow 的 API Key（模型调用走这个平台的接口）

### 2. 配置 API Key

当前版本的密钥读取方式比较简单，也是这个项目已知的不足：`amz.py` 开头 `_load_api_key` 函数会依次去两个写死在本机路径的 `.env` 文件里找密钥，路径写在文件顶部的 `ENV_FILE` 和 `FALLBACK_ENV` 常量里。

换一台电脑使用时，需要先把这两个常量改成你自己的 `.env` 文件路径。`.env` 文件内容格式为：

```text
API_KEY=你的 SiliconFlow API Key
```

也兼容 `MODEL_API_KEY=` 开头的一行。密钥不要提交到 GitHub。

模型默认用 `Qwen/Qwen3-VL-8B-Instruct`，想换模型可以设置环境变量 `AMZ_MODEL`，不用改代码。

找不到密钥时，程序会直接报错退出：`ERROR: API key not found. Set in .env_qwen3`。

### 3. 运行

在项目目录下执行：

```bash
python scripts/amz.py image analyze product.jpg
python scripts/amz.py listing generate --product-image product.jpg --category "Home & Kitchen"
python scripts/amz.py profit calc --price 25.99 --cost 10
```

## 使用示例

### 商品图片分析

```bash
# 默认分析：品类、材质、颜色、包装文字、卖点、受众、图片质量
python scripts/amz.py image analyze product.jpg

# 用 --prompt 指定分析角度
python scripts/amz.py image analyze product.jpg --prompt "Identify materials and quality indicators"
```

参数位置说明：`image analyze` 的图片路径是位置参数，直接跟在命令后面，没有 `--path` 参数。

### Listing 生成、优化与翻译

```bash
# 从图片生成（先识图，再生成）
python scripts/amz.py listing generate --product-image product.jpg --category "Home & Kitchen"

# 从文字描述生成
python scripts/amz.py listing generate --product-desc "不锈钢保温杯 500ml" --category "Kitchen"

# 优化现有 Listing（--title 必填）
python scripts/amz.py listing optimize --title "现有标题" --bullets "卖点1|卖点2" --description "现有描述"

# 翻译 Listing（--lang 默认 Japanese）
python scripts/amz.py listing translate --text "Listing 全文" --lang "German"
```

`listing generate` 的输出包含：标题、5 条五点描述、产品描述、后台搜索词、A+ 内容建议和前 10 个关键词，中英双语。

### 评论分析

```bash
python scripts/amz.py review analyze --input reviews.txt
python scripts/amz.py review analyze --text "评论原文"
```

输入超过约 8000 个字符时，代码只取前 8000 个字符送给模型，长评论文件会被截断，分析结果只覆盖前半部分。

### FBA 利润计算

```bash
python scripts/amz.py profit calc --price 29.99 --cost 7.50 --fba-fee 5.50 --referral-pct 15 --shipping 1.50 --ad-pct 10 --other 0.50
```

`--price` 和 `--cost` 必填，其余有默认值：FBA 费用 4.5、佣金比例 15%、运费 0、广告比例 10%、其他成本 0，币种默认 `$`，可用 `--currency` 修改。输出包含收入、各项成本明细、总成本、净利润、利润率和 ROI。这一项是本地公式计算，结果是确定的，不经过模型。

### 关键词、竞品与市场

```bash
python scripts/amz.py keywords research --product "保温杯" --description "不锈钢 500ml"
python scripts/amz.py compete analyze --image1 mine.jpg --image2 rival.jpg
python scripts/amz.py market trends --category "Pet Supplies"
```

`compete analyze` 只传一张图时，只输出这一张图的竞品视角分析；传两张图时，才会再做一次对比汇总。

### 批量处理

```bash
python scripts/amz.py batch images --dir ./products --delay 1
python scripts/amz.py batch listings --dir ./products --category "Home & Kitchen"
python scripts/amz.py batch report --dir ./products --price 29.99
```

批量命令会扫描目录下的 jpg、jpeg、png、webp 图片（`batch images` 还包含 gif）。结果默认写到该目录下的 `batch_results.json`、`batch_listings.json` 或 `batch_report.json`，可用 `--output` 指定路径；`batch report` 同时生成同名 Markdown 文件。

## 项目结构

```text
projects/amazon-agent/
├── README.md          # 本说明
├── SKILL.md           # 技能说明：触发场景、命令清单、工作流
├── agents/
│   └── openai.yaml    # 代理配置
└── scripts/
    └── amz.py         # 全部实现：模型调用、12 个子命令、利润计算
```

## 已知局限

- 密钥路径写死在本机 Windows 路径上，换电脑必须改代码里的常量，不便于分享和部署
- 全部逻辑挤在一个文件里，方便整体复制成一个技能包，但不方便单独测试某个功能
- 发送图片时统一按 PNG 的数据格式声明，实际图片是 JPG 或 WebP 时靠服务端兼容处理
- 模型请求没有重试和超时恢复，接口超时 120 秒后直接返回错误文本
- 没有自动化测试，利润计算的公式也没有测试用例覆盖
- 关键词和市场趋势是模型生成的参考内容，没有真实数据来源支撑（见功能总览的提醒）

## 后续改进

按优先级排，后续想做的事是：

1. 配置改造：密钥和模型都改从环境变量或项目根目录的 `.env` 读取，去掉写死的本机路径
2. 拆分文件：把模型调用、各个功能和利润计算拆成独立模块，补上利润计算的单元测试
3. 接真实数据：关键词和市场分析接入可查的数据来源，并在输出里标注数据出处，不再只靠模型生成
4. 再考虑检索增强：积累真实的 Listing 语料后，再评估是否引入向量检索（RAG）来参考同类商品写法 —— 这是后续计划，当前版本没有实现

## 一句话讲解

面试或演示时可以这样介绍这个项目：我用 Python 标准库写了一个单文件命令行工具，通过 SiliconFlow 接口调用 Qwen3-VL 多模态模型，用结构化提示词模板把识图、Listing 生成、评论分析等卖家任务做成 12 个子命令，其中利润计算是本地公式实现、不走模型；项目是学校练习作品，未上线，也没有用 Agent 框架、向量库和微调，这些是我下一步想补的方向。
