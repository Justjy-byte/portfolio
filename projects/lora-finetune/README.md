# LoRA 微调：让小模型学会写亚马逊 Listing

学校项目 · 练手用的小微调实验，不是生产模型。

## 这是什么

给一个小语言模型做 **LoRA 微调**，任务是：输入产品关键词，输出格式固定的亚马逊
Listing（标题 + 5 条卖点 + 一段描述）。数据是我自己写的 122 条英文 Listing
示例（61 个产品 × 2 种关键词写法），评估用另外 20 条没见过的产品/写法。

## LoRA 是什么（一句话）

LoRA（Low-Rank Adaptation）是一种**轻量微调**方法：把预训练好的大模型参数
全部冻结不动，只在它的注意力层旁边挂上两个很小的低秩矩阵（A 和 B），训练时
只更新这两个小矩阵。效果是：可训练参数从几亿降到几十万（本项目约
0.109%），普通 CPU 就能训，不用动原模型，也不会把它“训坏”——
想换回原模型，摘掉这两个小矩阵就行。

## 流水线

```
产品关键词
  → 切块/拼接成训练文本：prompt（任务说明+关键词） + completion（固定格式 Listing）
  → LoRA 训练（只训 adapter 参数，底座模型冻结）
  → 推理：底座模型 + adapter，贪心解码生成 Listing
  → 评估：同一批 20 条评估 prompt，底座 vs LoRA 对比打分
```

## 文件说明

| 文件 | 作用 |
|---|---|
| `data/make_data.py` | 生成数据集的脚本（含全部产品示例原文） |
| `data/extra_products.py` | 第二批产品示例 |
| `data/train.jsonl` | 122 条训练样本 |
| `data/eval.jsonl` | 20 条评估样本（4 个全新产品 + 16 种新写法） |
| `train.py` | LoRA 训练脚本（纯 PyTorch 循环） |
| `eval.py` | 底座 vs LoRA 对比评估 |
| `infer.py` | 单条推理：输关键词，出 Listing |
| `adapter/` | 训练出的 LoRA adapter（adapter_model.safetensors 2.2 MB + 配置 + 训练记录；tokenizer 文件是底座自带的，不用单独留） |
| `eval_results.json` | 20 条评估的底座/LoRA 输出原文与打分（可复核） |
| `requirements.txt` | 依赖 |

## 怎么跑

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 1. 训练（CPU，实测 12.7 分钟；1 epoch，见下方实测记录）
python train.py --model Qwen/Qwen2.5-0.5B-Instruct --epochs 1 --grad_checkpoint 0
# 模型也可写本地路径：--model models/Qwen2.5-0.5B-Instruct

# 2. 单条推理
python infer.py --keywords "insulated steel water bottle, 32 oz" --adapter adapter

# 3. 对比评估（底座 vs LoRA，同一批 20 条 prompt）
python eval.py --model Qwen/Qwen2.5-0.5B-Instruct --adapter adapter
```

## 底座模型与配置

- 底座模型：Qwen/Qwen2.5-0.5B-Instruct（0.5B 参数，共 494,032,768 参数）
- LoRA：r=8，alpha=16，dropout=0.05，目标模块 q_proj / v_proj
- 训练：1 epoch，lr=2e-4，batch=1 × 梯度累积 4，
  最大长度 512，bfloat16，CPU 训练（gradient checkpointing 关）
- 可训练参数：540,672 / 总参数 494,573,440（0.109%）
- 训练用时：12.7 分钟（761.9 秒），硬件：4 vCPU（AMD EPYC，AVX512-BF16）、8 GB 内存，无 GPU
- 训练 loss：step 5 时 2.73 → step 30 时 2.42（30 个优化步，122 条样本 × 1 epoch）

## 评估（实测，不是编的）

评分标准（每条 prompt 满分 5 分，全部是机械可复现的规则）：

1. 输出以 `Title:` 开头一行；
2. 有 `Key Features:` 且正好 5 条编号卖点；
3. 有 `Description:` 且正文 ≥ 30 字符；
4. 输出提到输入关键词中至少 2 个实词；
5. 标题 ≤ 200 字符且全文只有一个 `Title:`（不啰嗦、不重复任务）。

| 模型 | 平均分（满分 5） | 总分（满分 100） | 5 条卖点格式通过 |
|---|---|---|---|
| 底座 Qwen2.5-0.5B-Instruct | 2.0 | 40 | 9/20 |
| + LoRA（本项目） | **3.9** | **78** | 6/20 |

按评分点拆开看（20 条 prompt 中通过的条数）：

| 评分点 | 底座 | LoRA |
|---|---|---|
| 1. 以 `Title:` 开头 | 1 | **20** |
| 2. 正好 5 条编号卖点 | 9 | 6 |
| 3. `Description:` 正文 ≥ 30 字符 | 9 | **16** |
| 4. 提到 ≥2 个输入关键词实词 | 20 | 20 |
| 5. 标题 ≤200 字符且只有一个 `Title:` | 1 | **19** |

怎么读这个结果：LoRA 确实学会了格式——标题行从 1/20 涨到 20/20，
描述段从 9/20 涨到 16/20，平均分从 2.0 涨到 3.9。但第 2 点反而退了：
LoRA 学会了“写 5 条卖点”，但它写的是 `- ` 短横线卖点，而评分规则只认
`1. ` 这样的编号卖点，所以这点只过了 6/20。这是**评分规则和模型实际
学到的格式对不上**，不是模型没学会结构——打开 `eval_results.json` 对照
原文就能看到。另外 LoRA 生成到 220 token 上限时偶尔会开始重复写第二
份 Listing（20 条里有 1 条出现第二个 `Title:` 行）。

评估脚本是 `eval.py`，结果存在 `eval_results.json`，每条 prompt 的底座和
LoRA 输出原文都在里面，可以自己打开对照。

## 诚实说明（局限）

- 底座只有 0.5B 参数，数据只有 122 条、且全部是我自己按模板写的合成示例，
  不是真实亚马逊数据——这个实验练的是“学会固定格式”，不是“学会写出
  真实好卖的 Listing”。
- 微调只会让小模型更守格式，不会让它变聪明、变博学；在通用任务上，
  LoRA 版和底座没有可比性，也没有测过。
- 训练在 CPU 上完成，规模很小；换更大的底座、更多真实数据、GPU 训练，
  结果会完全不同。
- 没有用 LangChain，没有做 RAG，没有做 RLHF——微调就是微调，别混为一谈。
