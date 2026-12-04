"""向量 embedding 提供方：中文检索要强的关键。

背景：项目第一版用 ChromaDB 默认的 all-MiniLM-L6-v2（英文训练），
实测中文检索很弱（向量单路 6 道题只对 2 个答案块），所以改成中文模型。
提供方由环境变量 EMBEDDING_PROVIDER 选择：

- local（默认）：本机跑 BAAI/bge-small-zh-v1.5（中文训练的小模型，
  24M 参数，ONNX 本地推理，不用联网、不用 key）。
  用 fastembed 加载；第一次运行会从 HuggingFace 下载约 100MB 模型文件。
- siliconflow：调 SiliconFlow 的 embeddings 接口，用 BAAI/bge-m3
  （多语言大模型，中文强）。需要 SILICONFLOW_API_KEY，
  免费模型额度内不花钱（见 README“免费 key 怎么拿”）。
  没配 key 时自动回落到 local。

注意：本机代理环境下 huggingface_hub 的 httpx 会被 NO_PROXY 里
的 IPv6 写法（如 [::1]）搞崩，下载模型前先把 NO_PROXY 里带方括号
的条目去掉（只影响本进程，不改系统环境）。
"""

import os


def _sanitize_no_proxy():
    """去掉 NO_PROXY 里 httpx 解析不了的方括号 IPv6 条目。"""
    for key in ("NO_PROXY", "no_proxy"):
        val = os.environ.get(key)
        if not val:
            continue
        parts = [p for p in val.split(",") if "[" not in p]
        os.environ[key] = ",".join(parts)


class LocalChineseEmbedder:
    """本机中文 embedding：fastembed + BAAI/bge-small-zh-v1.5。"""

    MODEL_NAME = "BAAI/bge-small-zh-v1.5"

    def __init__(self):
        _sanitize_no_proxy()
        from fastembed import TextEmbedding

        self._model = TextEmbedding(self.MODEL_NAME)
        self.name = f"local:{self.MODEL_NAME}"
        self.dim = 512

    def embed(self, texts):
        return [list(map(float, v)) for v in self._model.embed(texts)]


class SiliconFlowEmbedder:
    """SiliconFlow embeddings API：BAAI/bge-m3（中文强）。"""

    MODEL_NAME = "BAAI/bge-m3"
    API_URL = "https://api.siliconflow.cn/v1/embeddings"

    def __init__(self, api_key):
        self._api_key = api_key
        self.name = f"siliconflow:{self.MODEL_NAME}"
        self.dim = 1024

    def embed(self, texts):
        import json
        import urllib.request

        out = []
        # 接口一次最多支持 16 条，分批调用
        for i in range(0, len(texts), 16):
            batch = texts[i : i + 16]
            body = json.dumps(
                {"model": self.MODEL_NAME, "input": batch}
            ).encode("utf-8")
            req = urllib.request.Request(
                self.API_URL,
                data=body,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + self._api_key,
                },
            )
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            out.extend([d["embedding"] for d in data["data"]])
        return out


def get_embedder():
    """按环境变量选择 embedding 提供方，返回 (embedder, 说明)。

    EMBEDDING_PROVIDER=siliconflow 且有 SILICONFLOW_API_KEY 时用
    SiliconFlow bge-m3；其他情况都用本机 bge-small-zh-v1.5。
    """
    provider = os.environ.get("EMBEDDING_PROVIDER", "local").strip().lower()
    api_key = os.environ.get("SILICONFLOW_API_KEY", "").strip()
    if provider == "siliconflow":
        if not api_key:
            raise RuntimeError(
                "EMBEDDING_PROVIDER=siliconflow 但没有设置 SILICONFLOW_API_KEY，"
                "请在 .env 里填 key，或把 EMBEDDING_PROVIDER 改回 local。"
            )
        return SiliconFlowEmbedder(api_key), "siliconflow:bge-m3"
    return LocalChineseEmbedder(), "local:bge-small-zh-v1.5"
