"""通用辅助函数"""
import json
from pathlib import Path
from typing import Any, Iterable, List, Optional


def ensure_directory(path: Path) -> None:
    """确保目录存在"""

    path.mkdir(parents=True, exist_ok=True)


def load_json(path: Path) -> Any:
    """加载JSON文件"""

    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def dump_json(path: Path, data: Any, ensure_ascii: bool = False) -> None:
    """写出JSON文件"""

    ensure_directory(path.parent)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=ensure_ascii, indent=2)


def flatten(iterable: Iterable[Iterable[Any]]) -> List[Any]:
    """扁平化嵌套可迭代对象"""

    return [item for sub in iterable for item in sub]
