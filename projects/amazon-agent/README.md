# 跨境电商 AI Agent / Amazon AI Agent

为亚马逊跨境卖家打造的 AI 智能助手，集成多项核心电商能力于一个 CLI 工具。

## 功能

- **商品图片分析** — 基于 Qwen3-VL 视觉模型，自动识别产品类型、材质、颜色、包装信息
- **Listing 生成与优化** — 从图片或描述一键生成/优化产品页面，支持多语言翻译
- **评论分析** — 批量分析用户评价，提炼优缺点与改进方向
- **FBA 利润计算** — ROI 预估与成本分析
- **关键词研究** — 关键词策略生成
- **竞品分析** — 竞品对比与市场趋势分析

## 技术栈

- Python
- Qwen3-VL (视觉语言模型)
- CLI (Click-based 命令行界面)

## 使用

```bash
python scripts/amz.py image analyze --path <image_path>
python scripts/amz.py listing generate --path <image_path>
python scripts/amz.py review analyze --file <reviews.csv>
python scripts/amz.py profit calc --cost 10 --price 25.99
```
