# 庄钧堯 · 作品集 / Portfolio

> 全栈开发 · AI 工程 · 跨平台应用

在线作品集：[https://Justjy-byte.github.io/portfolio](https://Justjy-byte.github.io/portfolio)

## 项目列表

### 1. 跨境电商 AI Agent
Python CLI 工具，集成 Qwen3-VL 视觉模型，支持亚马逊商品图片分析、Listing 生成优化、评论分析、FBA 利润计算、关键词研究、竞品分析等功能。

➡️ [查看源码](projects/amazon-agent/)

### 2. 葡萄酒分类分析
AI 课程设计项目，使用 SVM、决策树、随机森林三种算法对葡萄酒化学特征数据进行多分类对比，随机森林离线测试集准确率 96%。

➡️ [查看源码](projects/wine-classification/)

### 3. 音乐 MV 播放器小程序
基于 UniApp (Vue 3) 的跨平台音乐 MV 播放器，支持 Android / iOS / 微信小程序等多端运行。

➡️ [查看源码](projects/music-app/)

### 4. 葡萄酒分类预测服务
将葡萄酒分类实验升级为 Flask 预测服务：随机森林（100 棵树）根据 13 个化学特征预测 3 类葡萄酒，提供 /predict 与 /history 接口及网页表单，每次预测记入 SQLite。学校项目，本地运行，未部署。

➡️ [查看源码](projects/wine-backend/)

### 5. 迷你做饭小游戏 · 欢乐小厨
可玩的网页做饭游戏（HTML/CSS/JS）：3 种菜品、3 关难度曲线，核心循环为接单—选食材—烹饪—上菜，含计时、计分、准确率与结算系统，附策划文档说明数值与难度设计。学校项目。

➡️ [查看源码](projects/mini-cooking-game/)

### 6. 热门游戏反推拆解
独立设计分析：按统一模板拆解《胡闹厨房》、王者荣耀、原神三款游戏的核心循环、系统、数值与留存机制，各给出三点优点、三点改进与可借鉴的设计点。

➡️ [查看源码](projects/game-teardowns/)

### 7. 作品集知识库问答 RAG
纯 Python 知识库问答（无 LangChain）：以自己的项目文档（11 篇）为语料，Chroma + TF-IDF 混合检索，本地中文向量模型 bge-small-zh-v1.5，检索评估 6/6 命中；生成只依据检索到的原文，不编造答案。生成步骤尚未用真实模型 key 端到端实测。学校项目。

➡️ [查看源码](projects/rag-knowledge-base/)

### 8. 宠物猫养护前端
Vue 3 + Vite 的宠物猫养护前端：首页、喂食、体重（手写 SVG 折线图）、疫苗/驱虫、健康打卡 5 个标签页，数据存 localStorage，演示数据可一键清空，方便换成自家白猫的真实记录。学校项目。

➡️ [查看源码](projects/cat-care-frontend/)

### 9. LoRA 微调实验：亚马逊 Listing 生成
用 PEFT 对 Qwen2.5-0.5B-Instruct 做 LoRA 微调（r=8，仅训 54 万参数，占 0.11%），自写 122 条 Listing 样本，CPU 训练 12.7 分钟；同一批 20 条评估 prompt 上格式合规平均分从底座的 2.0/5 提升到 3.9/5。学校项目，adapter 权重未上传，按 README 用 train.py 复现。

➡️ [查看源码](projects/lora-finetune/)

### 10. 葡萄酒分类预测前端
Vue 3 + TypeScript + Pinia 前端，为自家 Flask 预测服务写的配套页面：13 个特征表单调 POST /predict 展示预测类别与概率条形图，GET /history 展示最近 20 条记录；Pinia 集中管理状态，API 层类型化并带 15 秒超时；加载 / 空 / 错误三种界面状态齐全，后端不通时明确报错并可切入标注过的演示模式。学校项目。

➡️ [查看源码](projects/wine-prediction-frontend/)

### 11. 宠物猫养护后端 API
Flask + SQLite 后端 API，为自家猫养护前端写的配套服务：喂食 / 体重 / 疫苗驱虫 / 健康打卡四类资源都有增删改查，列表支持分页，X-API-Key 鉴权（无 key 返回 401），输入校验失败返回 400；pytest 13 个测试覆盖增删改查、分页与 401 / 400 / 404。学校项目，本地运行，未部署。

➡️ [查看源码](projects/cat-care-backend/)

### 12. 《欢乐小厨》完整游戏设计文档
为自家迷你做饭小游戏写的扩展 GDD：核心循环为接单—选食材—烹饪—上菜，单灶台取舍为核心决策点；设计 5 道新菜与第 4–10 关进阶表、经济与升级系统（第二个灶台 150 金币）、星级评定与留存付费原则，并写出试玩计划与“太难/太简单”判定标准；已实现 3 关/3 道菜的数值与仓库代码一致，扩展部分为设计、未实现，没有真实玩家试玩数据。学校项目。

➡️ [查看源码](projects/cooking-game-gdd/)

---

© 2025 庄钧堯
