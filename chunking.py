"""把 docs/ 里的 Markdown 切成可检索的文本块。

切分规则（写死在这里，面试能讲清楚）：
1. 先按 Markdown 标题（# / ## / ###）切成段；
2. 一段超过 MAX_CHARS 就按句号/换行再切，块与块之间保留 OVERLAP 个字符
   的重叠，避免关键句正好被切在边界上；
3. 每个块都记下它来自哪个文件、属于哪个标题，检索命中时能展示来源。
"""

import re
from pathlib import Path

MAX_CHARS = 400
OVERLAP = 80

HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$", re.M)

# 文件名 -> 中文项目名：块文本前会加上“[中文名 / 标题]”，
# 让检索能按中文项目名命中（语料是中文，英文文件名本身匹配不上中文提问）。
SOURCE_TITLES = {
    "portfolio-readme": "作品集",
    "amazon-agent": "亚马逊 Agent",
    "wine-classification": "葡萄酒分类",
    "music-app": "音乐小程序",
    "wine-backend": "葡萄酒后端服务",
    "mini-cooking-game": "做饭小游戏",
    "game-teardowns": "游戏拆解",
    "teardown-overcooked": "胡闹厨房拆解",
    "teardown-honor-of-kings": "王者荣耀拆解",
    "teardown-genshin-impact": "原神拆解",
}


def split_by_headings(text):
    """按标题切成 (标题, 正文) 的段落；标题前的文字归入“开头”。"""
    sections = []
    current_title = "开头"
    current_lines = []
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            if current_lines:
                sections.append((current_title, "\n".join(current_lines).strip()))
            current_title = m.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)
    if current_lines:
        sections.append((current_title, "\n".join(current_lines).strip()))
    return [(t, b) for t, b in sections if b]


def split_long(text, max_chars=MAX_CHARS, overlap=OVERLAP):
    """把一段长文本切成带重叠的块，尽量在句号或换行处断开。"""
    if len(text) <= max_chars:
        return [text]
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        if end < len(text):
            # 尽量在最后一个句号/换行处断开
            cut = max(text.rfind("。", start, end), text.rfind("\n", start, end))
            if cut > start + 100:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = end - overlap
    return [c for c in chunks if c]


def chunk_file(path):
    """切一个 Markdown 文件，返回 [{text, source, heading}]。"""
    text = Path(path).read_text(encoding="utf-8")
    title = SOURCE_TITLES.get(Path(path).stem, Path(path).stem)
    out = []
    for heading, body in split_by_headings(text):
        for piece in split_long(body):
            out.append({
                "text": f"[{title} / {heading}] " + piece,
                "source": Path(path).name,
                "heading": heading,
            })
    return out


def chunk_docs(docs_dir):
    """切 docs/ 下全部 .md 文件。"""
    docs_dir = Path(docs_dir)
    chunks = []
    for path in sorted(docs_dir.glob("*.md")):
        chunks.extend(chunk_file(path))
    return chunks


if __name__ == "__main__":
    import sys
    chunks = chunk_docs(Path(__file__).parent / "docs")
    print(f"文档块总数: {len(chunks)}")
    for c in chunks[:3]:
        print("----", c["source"], "|", c["heading"])
        print(c["text"][:200])
