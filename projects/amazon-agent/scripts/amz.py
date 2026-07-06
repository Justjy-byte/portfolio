#!/usr/bin/env python3
"""amz.py - Amazon AI Agent CLI"""
import base64, json, os, sys, urllib.request
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
from dataclasses import dataclass
from typing import Optional

ENV_FILE = r"D:\codex\日常\scripts\.env_qwen3"
FALLBACK_ENV = r"D:\codex\日常\mcp-vision-web-bridge\.env"
DEFAULT_API_URL = "https://api.siliconflow.cn/v1/chat/completions"
DEFAULT_MODEL = "Qwen/Qwen3-VL-8B-Instruct"

def _load_api_key():
    for env_path in (ENV_FILE, FALLBACK_ENV):
        if os.path.exists(env_path):
            for line in open(env_path, "r", encoding="utf-8"):
                for prefix in ("API_KEY=", "MODEL_API_KEY="):
                    if line.startswith(prefix):
                        return line.split("=", 1)[1].strip()
    return None

API_KEY = _load_api_key()
MODEL = os.environ.get("AMZ_MODEL") or DEFAULT_MODEL

def call_vision(image_path, prompt):
    if not API_KEY: return "ERROR: API key not found"
    if not os.path.exists(image_path): return f"ERROR: File not found: {image_path}"
    with open(image_path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode()
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": [
        {"type": "text", "text": prompt},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}}
    ]}], "max_tokens": 2048}).encode()
    req = urllib.request.Request(DEFAULT_API_URL, data=body,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=120)
        return json.loads(resp.read().decode())["choices"][0]["message"]["content"]
    except Exception as e:
        return f"ERROR: {e}"

def call_llm(messages, max_tokens=2048):
    if not API_KEY: return "ERROR: API key not found"
    body = json.dumps({"model": MODEL, "messages": messages,
        "max_tokens": max_tokens, "temperature": 0.7}).encode()
    req = urllib.request.Request(DEFAULT_API_URL, data=body,
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
    try:
        resp = urllib.request.urlopen(req, timeout=120)
        return json.loads(resp.read().decode())["choices"][0]["message"]["content"]
    except Exception as e:
        return f"ERROR: {e}"

# === Image Analysis ===
def cmd_image_analyze(args):
    prompt = args.prompt or (
        "Analyze this Amazon product image in detail. Extract:\n"
        "1. Product type and category\n2. Materials, colors, shape, size\n"
        "3. Packaging text\n4. Key features\n5. Target audience\n"
        "6. Image quality for Amazon standards")
    result = call_vision(args.path, prompt)
    print(result)

# === Listing Generation ===
def cmd_listing_generate(args):
    if args.product_image:
        analysis = call_vision(args.product_image,
            "Extract detailed product information: type, materials, colors, size, "
            "key features, target audience, packaging text.")
        product_context = analysis
    elif args.product_desc:
        product_context = args.product_desc
    else:
        print("ERROR: provide --product-image or --product-desc"); return
    cat = f" for category: {args.category}" if args.category else ""
    print(call_llm([{"role": "user", "content": (
        f"Generate a complete Amazon listing{cat} from this info:\n{product_context}\n\n"
        "Output in Chinese and English:\n1. TITLE (under 200 chars)\n2. 5 BULLET POINTS\n"
        "3. DESCRIPTION (2-3 paragraphs)\n4. BACKEND SEARCH TERMS\n"
        "5. A+ CONTENT suggestions\n6. TOP 10 KEYWORDS")}], max_tokens=4096))

def cmd_listing_optimize(args):
    ctx = f"Title: {args.title}\nBullets: {args.bullets}\nDesc: {args.description}\n"
    print(call_llm([{"role": "user", "content": (
        f"Optimize this Amazon listing:\n{ctx}\n\n"
        "Provide:\n1. LISTING AUDIT\n2. OPTIMIZED TITLE\n3. OPTIMIZED BULLETS\n"
        "4. OPTIMIZED DESCRIPTION\n5. KEYWORD GAPS\n6. PRIORITY CHANGES")}], max_tokens=4096))

def cmd_listing_translate(args):
    print(call_llm([{"role": "user", "content": (
        f"Translate this Amazon listing to {args.lang}, Amazon-optimized:\n{args.text}")}], max_tokens=4096))

# === Review Analysis ===
def cmd_review_analyze(args):
    if args.input:
        with open(args.input, "r", encoding="utf-8") as f: reviews = f.read()
    elif args.text: reviews = args.text
    else: print("ERROR: provide --input or --text"); return
    print(call_llm([{"role": "user", "content": (
        f"Analyze these Amazon reviews:\n{reviews[:8000]}\n\n"
        "Identify:\n1. Sentiment ratio\n2. Top 5 PROS\n3. Top 5 CONS\n"
        "4. Customer confusion points\n5. Quality issues\n"
        "6. Feature requests\n7. Listing improvements")}], max_tokens=2048))

# === Profit Calculator ===
@dataclass
class FBAProfit:
    price: float; cost: float; fba_fee: float; ref_pct: float
    shipping: float; ad_pct: float; other: float; currency: str
    @property
    def ref_fee(self): return self.price * self.ref_pct
    @property
    def total(self): return self.cost + self.fba_fee + self.ref_fee + self.shipping + self.other + self.price * self.ad_pct
    @property
    def profit(self): return self.price - self.total
    @property
    def margin(self): return (self.profit / self.price * 100) if self.price > 0 else 0
    def report(self):
        c = self.currency
        return (
            f"{'='*50}\n  Amazon FBA Profit Calculator\n{'='*50}\n\n"
            f"  Revenue:\n    Selling Price:          {c}{self.price:.2f}\n\n"
            f"  Costs:\n    Product Cost:           {c}{self.cost:.2f}\n"
            f"    FBA Fee:                {c}{self.fba_fee:.2f}\n"
            f"    Referral Fee ({self.ref_pct*100:.0f}%):      {c}{self.ref_fee:.2f}\n"
            f"    Shipping:               {c}{self.shipping:.2f}\n"
            f"    Ad Cost ({self.ad_pct*100:.0f}%):         {c}{self.price * self.ad_pct:.2f}\n"
            f"    Other:                  {c}{self.other:.2f}\n"
            f"    {'-'*37}\n"
            f"    Total Cost:             {c}{self.total:.2f}\n\n"
            f"  Profit:\n    Net Profit:             {c}{self.profit:.2f}\n"
            f"    Profit Margin:          {self.margin:.1f}%\n"
            f"    ROI:                    {((self.profit/self.total)*100) if self.total > 0 else 0:.1f}%\n"
            f"{'='*50}")

def cmd_profit_calc(args):
    p = FBAProfit(args.price, args.cost, args.fba_fee, args.referral_pct/100,
                  args.shipping, args.ad_pct/100, args.other, args.currency)
    print(p.report())

# === Keywords ===
def cmd_keywords(args):
    ctx = f"Product: {args.product}\nDesc: {args.description or 'N/A'}\n"
    print(call_llm([{"role": "user", "content": (
        f"Generate Amazon keyword strategy:\n{ctx}\n\n"
        "Provide:\n1. Top 20 high-volume keywords\n2. Top 30 long-tail keywords\n"
        "3. Backend search terms (no commas, no repeats)\n4. Category keywords\n"
        "5. Sponsored Products keywords (top 10)")}], max_tokens=4096))

# === Competitor Analysis ===
def cmd_compete(args):
    analyses = []
    if args.image1:
        analyses.append(f"=== Product 1 ===\n{call_vision(args.image1, 'Analyze for competitive intelligence. Extract: product type, materials, packaging, price tier, target audience, key features, image quality.')}")
    if args.image2:
        analyses.append(f"=== Product 2 ===\n{call_vision(args.image2, 'Analyze for competitive intelligence. Extract: product type, materials, packaging, price tier, target audience, key features, image quality.')}")
    if not analyses: print("ERROR: provide at least one image"); return
    if len(analyses) == 2:
        print(call_llm([{"role": "user", "content": (
            f"Compare these products:\n{analyses[0]}\n{analyses[1]}\n\n"
            "Provide:\n1. Comparison table\n2. Advantages of each\n3. Weaknesses\n"
            "4. Which sells better\n5. Recommendations")}], max_tokens=4096))
    else: print(analyses[0])

# === Market Trends ===
def cmd_market(args):
    print(call_llm([{"role": "user", "content": (
        f"Analyze Amazon market for category: {args.category}\n\n"
        "Provide:\n1. Market size estimate\n2. Growth trends\n3. Key competitors\n"
        "4. Price range analysis\n5. Seasonal patterns\n6. Customer pain points\n"
        "7. Differentiation opportunities\n8. Entry barriers\n9. Profit potential\n"
        "10. Recommended strategy")}], max_tokens=4096))

# === CLI ===

import glob, time

def cmd_batch_images(args):
    ext = (".jpg", ".jpeg", ".png", ".webp", ".gif")
    images = []
    for e in ext:
        images.extend(glob.glob(os.path.join(args.dir, "*" + e)))
        images.extend(glob.glob(os.path.join(args.dir, "*" + e.upper())))
    if not images:
        print(f"No images found in {args.dir}"); return
    print(f"[amz] Found {len(images)} images")
    results = []
    for i, img in enumerate(images, 1):
        print("  [" + str(i) + "/" + str(len(images)) + "] " + os.path.basename(img) + "...")
        result = call_vision(img, args.prompt or "Analyze this Amazon product image. Extract: product type, materials, colors, features, target audience.")
        results.append({"image": img, "analysis": result})
        if i < len(images) and args.delay:
            time.sleep(args.delay)
    out = args.output or os.path.join(args.dir, "batch_results.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[amz] Saved to {out}")

def cmd_batch_listings(args):
    ext = (".jpg", ".jpeg", ".png", ".webp")
    images = []
    for e in ext:
        images.extend(glob.glob(os.path.join(args.dir, "*" + e)))
        images.extend(glob.glob(os.path.join(args.dir, "*" + e.upper())))
    if not images:
        print(f"No images found"); return
    cat = args.category or "General"
    print(f"[amz] Generating listings for {len(images)} products")
    results = []
    for i, img in enumerate(images, 1):
        name = os.path.basename(img)
        print("  [" + str(i) + "/" + str(len(images)) + "] " + name + "...")
        analysis = call_vision(img, "Extract product details: type, materials, colors, size, features, audience.")
        listing = call_llm([{"role": "user", "content": "Generate Amazon listing for category: " + cat + ". Product info:\n" + analysis + "\n\nOutput: TITLE | 5 BULLETS | DESCRIPTION | BACKEND KEYWORDS"}], max_tokens=2048)
        results.append({"image": name, "analysis": analysis, "listing": listing})
        if i < len(images) and args.delay:
            time.sleep(args.delay)
    out = args.output or os.path.join(args.dir, "batch_listings.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"[amz] Saved to {out}")

def cmd_batch_report(args):
    import glob, time
    ext = (".jpg", ".jpeg", ".png", ".webp")
    images = set()
    for e in ext:
        for f in glob.glob(os.path.join(args.dir, "*" + e)):
            images.add(f)
        for f in glob.glob(os.path.join(args.dir, "*" + e.upper())):
            images.add(f)
    images = sorted(images)
    if not images:
        print("No images found"); return
    print("Generating report for " + str(len(images)) + " products...")
    results = []
    for i, img in enumerate(images, 1):
        name = os.path.basename(img)
        print("  [" + str(i) + "/" + str(len(images)) + "] " + name + "...")
        analysis = call_vision(img, "Detailed product analysis for Amazon listing.")
        prompt = "Generate listing:\n" + analysis + "\n\nTitle | 5 Bullets | Keywords"
        listing = call_llm([{"role": "user", "content": prompt}], max_tokens=2048)
        profit_note = ""
        if args.price:
            p2 = "FBA profit estimate at $" + str(args.price) + ": " + analysis
            profit_note = call_llm([{"role": "user", "content": p2}], max_tokens=1024)
        results.append({"product": name, "analysis": analysis, "listing": listing, "profit_note": profit_note})
        if i < len(images) and args.delay:
            time.sleep(args.delay)
    out = args.output or os.path.join(args.dir, "batch_report.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    md_out = out.replace(".json", ".md")
    with open(md_out, "w", encoding="utf-8") as f:
        for r in results:
            f.write("# " + r["product"] + "\n\n")
            f.write("## Analysis\n" + r["analysis"] + "\n\n")
            f.write("## Listing\n" + r["listing"] + "\n\n")
            f.write("---\n\n")
    print("JSON: " + out)
    print("MD:   " + md_out)


def main():
    import argparse
    p = argparse.ArgumentParser(prog="amz", description="Amazon AI Agent - Cross-border e-commerce toolkit")
    sub = p.add_subparsers(dest="cmd", required=True)

    # image analyze
    ia = sub.add_parser("image", help="Image analysis").add_subparsers(dest="sub", required=True)
    ia_a = ia.add_parser("analyze", help="Analyze product image")
    ia_a.add_argument("path", help="Image path"); ia_a.add_argument("--prompt", help="Custom prompt")

    # listing (sub-sub)
    ls = sub.add_parser("listing", help="Listing tools").add_subparsers(dest="sub", required=True)
    lg = ls.add_parser("generate", help="Generate listing")
    lg.add_argument("--product-image", help="Image path"); lg.add_argument("--product-desc", help="Product info")
    lg.add_argument("--category", help="Category")
    lo = ls.add_parser("optimize", help="Optimize listing")
    lo.add_argument("--title", required=True); lo.add_argument("--bullets"); lo.add_argument("--description")
    lt = ls.add_parser("translate", help="Translate listing")
    lt.add_argument("--text", required=True); lt.add_argument("--lang", default="Japanese")

    # review analyze
    rv = sub.add_parser("review", help="Review analysis").add_subparsers(dest="sub", required=True)
    ra = rv.add_parser("analyze", help="Analyze reviews")
    ra.add_argument("--input"); ra.add_argument("--text")

    # profit calc
    pf = sub.add_parser("profit", help="Profit calculator").add_subparsers(dest="sub", required=True)
    pc = pf.add_parser("calc", help="Calculate profit")
    for a in [("--price", True), ("--cost", True), ("--fba-fee", False, 4.5), ("--referral-pct", False, 15.0),
              ("--shipping", False, 0.0), ("--ad-pct", False, 10.0), ("--other", False, 0.0)]:
        pc.add_argument(a[0], type=float, required=a[1], default=a[2] if len(a) > 2 else None, help="")
    pc.add_argument("--currency", default="$")

    # keywords research
    kw = sub.add_parser("keywords", help="Keywords").add_subparsers(dest="sub", required=True)
    kr = kw.add_parser("research", help="Research keywords")
    kr.add_argument("--product", required=True); kr.add_argument("--description")

    # compete analyze
    cp = sub.add_parser("compete", help="Competitor analysis").add_subparsers(dest="sub", required=True)
    ca = cp.add_parser("analyze", help="Analyze competitors")
    ca.add_argument("--image1"); ca.add_argument("--image2")

    # market trends
    mk = sub.add_parser("market", help="Market intelligence").add_subparsers(dest="sub", required=True)
    mt = mk.add_parser("trends", help="Market trends")
    mt.add_argument("--category", required=True)

    # batch
    bt = sub.add_parser("batch", help="Batch processing")
    bt_sub = bt.add_subparsers(dest="sub", required=True)
    bi = bt_sub.add_parser("images", help="Batch analyze images")
    bi.add_argument("--dir", required=True); bi.add_argument("--prompt")
    bi.add_argument("--output"); bi.add_argument("--delay", type=int, default=1)
    bl = bt_sub.add_parser("listings", help="Batch generate listings")
    bl.add_argument("--dir", required=True); bl.add_argument("--category")
    bl.add_argument("--output"); bl.add_argument("--delay", type=int, default=2)
    br = bt_sub.add_parser("report", help="Batch generate report")
    br.add_argument("--dir", required=True); br.add_argument("--price")
    br.add_argument("--output"); br.add_argument("--delay", type=int, default=2)

    args = p.parse_args()
    if not API_KEY: print("ERROR: API key not found. Set in .env_qwen3"); sys.exit(1)

    dispatch = {
        ("batch","images"): cmd_batch_images, ("batch","listings"): cmd_batch_listings, ("batch","report"): cmd_batch_report,
        ("image","analyze"): cmd_image_analyze, ("listing","generate"): cmd_listing_generate,
        ("listing","optimize"): cmd_listing_optimize, ("listing","translate"): cmd_listing_translate,
        ("review","analyze"): cmd_review_analyze, ("profit","calc"): cmd_profit_calc,
        ("keywords","research"): cmd_keywords, ("compete","analyze"): cmd_compete,
        ("market","trends"): cmd_market}
    handler = dispatch.get((args.cmd, args.sub))
    if handler: handler(args)
    else: p.print_help()

if __name__ == "__main__":
    main()
