"""调用大模型生成回答（RAG 的 G = Generate）。

模型：Qwen（与亚马逊 Agent 项目同一家供应商 SiliconFlow），
只从环境变量 SILICONFLOW_API_KEY 读 key（或项目根目录的本地 .env
文件，见 config.py），代码里绝不写 key，.env 也绝不提交。

没有 key 时：不伪造答案，调用方改走“只检索”模式。
"""

import json
import os
import urllib.request

from config import load_dotenv

load_dotenv()

API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL = os.environ.get("SILICONFLOW_MODEL", "Qwen/Qwen3-8B")

SYSTEM_PROMPT = (
    "你是庄钧堯个人作品集的问答助手。只能根据下面提供的资料回答问题，"
    "不要编造资料里没有的内容；资料里没有答案时，直接说“资料里没有提到”，"
    "不要猜测。回答用中文，简明扼要，末尾注明依据的资料文件名。"
)


def build_prompt(question, passages):
    """把检索到的段落拼进提示词。"""
    parts = []
    for i, p in enumerate(passages):
        header = "【资料 %d：%s / %s】" % (i + 1, p["source"], p["heading"])
        parts.append(header + "\n" + p["text"])
    context = "\n\n".join(parts)
    return SYSTEM_PROMPT + "\n\n资料：\n" + context + "\n\n问题：" + question + "\n\n回答："


def generate(question, passages):
    """有 key 时调模型；无 key 时返回 None，由调用方走只检索模式。"""
    api_key = os.environ.get("SILICONFLOW_API_KEY")
    if not api_key:
        return None
    body = json.dumps({
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_prompt(question, passages)},
        ],
        "temperature": 0.3,
        "max_tokens": 1024,
    }).encode("utf-8")
    req = urllib.request.Request(
        API_URL, data=body,
        headers={
            "Content-Type": "application/json",
            "Authorization": "Bearer " + api_key,
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["choices"][0]["message"]["content"].strip()
