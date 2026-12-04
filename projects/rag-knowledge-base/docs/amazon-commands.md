# 亚马逊 Agent 子命令清单

亚马逊 AI Agent（`scripts/amz.py`）共有 12 个子命令，每条命令独立成段，方便检索时按命令名命中。

## 子命令总览

12 个子命令是：image analyze、listing generate、listing optimize、listing translate、review analyze、profit calc、keywords research、compete analyze、market trends、batch images、batch listings、batch report。其中 profit calc 是本地计算、不调用模型，其余 11 个都调用模型；batch images、batch listings、batch report 是 3 个批量命令。

## image analyze

分析商品图：品类、材质、颜色、包装文字、卖点、受众、图片质量。视觉模型调用。

## listing generate

从图片或文字描述生成完整 Listing，中英双语输出。先识图提取信息，再由模型生成。

## listing optimize

审计现有 Listing，给出优化后的标题、五点、描述和关键词缺口。模型调用。

## listing translate

把 Listing 翻译到其他站点语言。模型调用。

## review analyze

分析评论：好评/差评比例、优缺点、困惑点、质量问题、改进建议。模型调用。

## profit calc

计算 FBA 净利润、利润率和 ROI，输出成本明细。本地计算，不调用模型。

## keywords research

生成关键词策略：高流量词、长尾词、后台搜索词、广告词。模型调用。结果是模型生成的分析，不是真实市场数据。

## compete analyze

对比两张竞品图，给出对比表、各自优劣和建议。视觉模型加模型汇总。

## market trends

按类目生成市场趋势分析框架。模型调用。结果是模型生成的分析，不是真实市场数据。

## batch images

批量分析一个文件夹里的商品图，结果存为 JSON。循环调用视觉模型。

## batch listings

批量为一个文件夹的商品图生成 Listing，结果存为 JSON。循环调用识图加生成。

## batch report

批量生成分析加 Listing 报告，同时输出 JSON 和 Markdown。循环调用视觉模型加模型。
