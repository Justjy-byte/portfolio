"""读本地 .env 文件（只做一件事，不引入新依赖）。

规则：
- 只读项目根目录下的 .env；文件不存在就什么都不做；
- 只补充环境变量里还没有的变量，系统里已有的优先；
- .env 本身在 .gitignore 里，永远不会被提交到 GitHub。
  key 只能放在本地 .env 或环境变量里，绝不能写进代码或 README。
"""

import os
from pathlib import Path


def load_dotenv():
    env_path = Path(__file__).parent / ".env"
    if not env_path.exists():
        return
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("\"").strip("'")
        if key and key not in os.environ:
            os.environ[key] = value
