"""obfuscation.py — 混淆的最小示範 (obfuscation)。

真正的「程式碼虛擬化」(Denuvo / VMProtect 在做的)非常複雜。
這裡只示範最基本的「字串混淆」:把敏感字串用 XOR 藏起來,
讓人不能直接在檔案裡用肉眼、或 `strings` 指令看到明文。

⚠️ 這擋不住認真的破解者(程式執行時字串還是會還原到記憶體)。
Python 是 bytecode,本身就很好逆向。想認真混淆 Python 要用 PyArmor;
想認真保護,得改用原生程式 + VMProtect / Themida 這類工具。
"""
from __future__ import annotations

_KEY = 0x5A


def _xor(data: bytes) -> bytes:
    return bytes(b ^ _KEY for b in data)


def hide(text: str):
    return list(_xor(text.encode()))


def reveal(blob) -> str:
    return _xor(bytes(blob)).decode()
