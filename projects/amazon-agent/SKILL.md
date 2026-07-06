---
name: amz-agent
description: >
  AI-powered cross-border e-commerce agent for Amazon sellers.
  Use when the user asks to: analyze Amazon product images, generate/optimize
  product listings, analyze product reviews, calculate FBA profit, research
  keywords, analyze competitors, or research market trends.
  Trigger scenarios: listing optimization, product image analysis, review
  analysis, profit calculation, keyword research, competitor analysis,
  market research, or any cross-border e-commerce request.
---

# Amazon AI Agent

## Overview

A CLI-based AI agent that integrates multiple cross-border e-commerce
capabilities: product image analysis (via Qwen3-VL), listing generation
and optimization, review analysis, FBA profit calculation, keyword research,
competitor analysis, and market intelligence.

All capabilities are accessed through a single CLI script.

## Quick Start

Run commands via the CLI script:

`
python C:\Users\ALEX\.codex\skills\amz-agent\scripts\amz.py <command> <subcommand> [options]
`

Available commands:

| Command | Subcommand | Purpose |
|---------|-----------|---------|
| image | analyze | Analyze a product image with AI vision |
| listing | generate | Generate complete listing from image or description |
| listing | optimize | Optimize existing listing for conversions |
| listing | translate | Translate listing to another language |
| review | analyze | Analyze product reviews for insights |
| profit | calc | Calculate FBA profit and ROI |
| keywords | research | Generate keyword strategy |
| compete | analyze | Compare competitor products from images |
| market | trends | Market trend analysis for a category |

## Core Capabilities

### 1. Product Image Analysis

Analyze Amazon product images to extract product type, materials, colors,
features, packaging text, target audience, and image quality assessment.

`
python amz.py image analyze path/to/product.jpg
`

Custom prompt for specific angles:
`
python amz.py image analyze path/to/image.jpg --prompt "Identify materials and quality indicators"
`

### 2. Listing Generation

Generate a complete Amazon listing (title, bullet points, description, backend
search terms, A+ content suggestions, keywords) from a product image or
text description. Output is bilingual (Chinese + English).

From image:
`
python amz.py listing generate --product-image product.jpg --category "Home & Kitchen"
`

From text:
`
python amz.py listing generate --product-desc "Description text" --category "Category"
`

### 3. Listing Optimization

Audit and optimize existing listings for higher conversion rate and search
rank. Provides audit, optimized title/bullets/description, keyword gaps,
and priority changes.

`
python amz.py listing optimize --title "Title" --bullets "F1|F2|F3" --description "Desc"
`

### 4. Listing Translation

Translate listings for other Amazon marketplaces with optimized translations.

`
python amz.py listing translate --text "Listing text" --lang "German"
`

### 5. Review Analysis

Analyze product reviews for sentiment, top pros/cons, confusion points,
quality issues, feature requests, and listing improvements.

From file:
`
python amz.py review analyze --input reviews.txt
`

Inline:
`
python amz.py review analyze --text "Review text here"
`

### 6. FBA Profit Calculator

Calculate profitability with full cost breakdown.

`
python amz.py profit calc --price 29.99 --cost 7.50 --fba-fee 5.50 --referral-pct 15 --shipping 1.50 --ad-pct 10 --other 0.50
`

Output: Net Profit, Profit Margin %, ROI %, full breakdown.

### 7. Keyword Research

Generate a comprehensive keyword strategy.

`
python amz.py keywords research --product "Product Name" --description "Description"
`

### 8. Competitor Analysis

Compare competitor products from images head-to-head.

`
python amz.py compete analyze --image1 product1.jpg --image2 product2.jpg
`

### 9. Market Intelligence

Research market trends for any category.

`
python amz.py market trends --category "Category Name"
`

## Workflow Patterns

### Product Research
1. market trends to identify opportunities
2. keywords research to validate demand
3. profit calc to check viability

### Listing Creation
1. image analyze to understand product
2. listing generate to create listing
3. listing optimize to refine

### Competitor Analysis
1. compete analyze to compare products
2. review analyze on competitor reviews to find gaps
3. keywords research to identify opportunities
4. listing generate for a differentiated listing

## Configuration

Credentials from:
- D:\codex\日常\scripts\.env_qwen3 (primary)
- D:\codex\日常\mcp-vision-web-bridge\.env (fallback)

Format:
`
API_KEY=sk-...
MODEL=Qwen/Qwen3-VL-8B-Instruct
`

Override model via AMZ_MODEL env var.


### 10. Batch Processing

Process multiple products automatically. Great for bulk orders.

**Batch analyze images:**
`
python amz.py batch images --dir "C:\\path\\to\\images" --delay 1
`

**Batch generate listings:**
`
python amz.py batch listings --dir "C:\\path\\to\\images" --category "Home & Kitchen"
`

**Comprehensive batch report (analysis + listing + profit):**
`
python amz.py batch report --dir "C:\\path\\to\\images" --price 29.99
`

Output is saved as JSON and Markdown report.

## Service Menu

A ready-to-use pricing menu is available at:
amz-service-site/服务定价菜单.md

A professional service website is available at:
amz-service-site/index.html


## References

For Amazon best practices: references/amazon-listing-best-practices.md
For FBA profit calculation details: references/fba-profit-calculator.md
