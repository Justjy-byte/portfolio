# 葡萄酒分类分析 / Wine Classification

人工智能课程设计项目，基于葡萄酒化学特征数据进行多分类对比实验。

## 数据集

包含 13 个化学特征（酒精含量、苹果酸、灰分、镁、总酚类等），3 类葡萄酒。

## 算法对比

| 算法 | 说明 |
|------|------|
| SVM (线性核) | 使用 StandardScaler 标准化，线性核函数 |
| 决策树 (预剪枝) | entropy 准则，max_depth=5, min_samples_split=10 |
| 随机森林 | 100 棵树，n_jobs=-1 |

## 评估指标

- 准确率
- 混淆矩阵
- 分类报告
- 特征重要性排序

## 文件

- `wine_classification.py` — 完整实验代码
- `wine_data.csv` — 葡萄酒数据集
- `人工智能课程报告.docx` — 实验报告
