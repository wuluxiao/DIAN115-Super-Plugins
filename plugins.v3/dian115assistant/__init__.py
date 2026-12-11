"""DIAN115-Super 编译版加载壳（不含业务逻辑）。

真正的实现是同目录下与本机 Python 版本、CPU 架构匹配的 .so 文件，
这里按导入顺序手动加载，不使用相对导入，以兼容 MoviePilot 的插件加载方式。
"""

import importlib.machinery
import importlib.util
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent


def _find_binary(name: str) -> Path:
    for suffix in importlib.machinery.EXTENSION_SUFFIXES:
        path = _HERE / f"{name}{suffix}"
        if path.exists():
            return path
    raise ImportError(
        f"DIAN115-Super 未找到与当前环境匹配的二进制文件（Python {sys.version.split()[0]}），"
        "请联系作者获取对应版本"
    )


def _load(name: str, fullname: str, package: str):
    spec = importlib.util.spec_from_file_location(fullname, _find_binary(name))
    module = importlib.util.module_from_spec(spec)
    module.__package__ = package
    sys.modules[fullname] = module
    spec.loader.exec_module(module)
    return module


_package = __package__ or __name__
_adapter = _load("openapi_adapter", f"{_package}.openapi_adapter", _package)
_core = _load("__init__", f"{_package}._core", _package)

for _key, _value in vars(_core).items():
    if not _key.startswith("__"):
        globals()[_key] = _value
