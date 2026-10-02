"""integrity.py — 完整性自我檢查。

概念:程式執行時,重新計算自己「受保護檔案」的 SHA-256,
和一份「簽章過的清單 manifest.json」比對。只要有人改過任何一個位元組,
雜湊就對不上,程式就拒絕執行。

manifest 本身也用廠商密鑰簽章,避免有人改完程式後,順手把清單一起改掉。
"""
from __future__ import annotations
import hashlib
import hmac
import json
import os

from secret import VENDOR_SECRET

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "manifest.json")

# 要保護、會被檢查的檔案清單
PROTECTED_FILES = [
    "app.py",
    "license.py",
    "integrity.py",
    "antidebug.py",
    "machine_id.py",
    "obfuscation.py",
    "secret.py",
]


def _hash_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def build_manifest() -> None:
    hashes = {name: _hash_file(os.path.join(HERE, name)) for name in PROTECTED_FILES}
    payload = json.dumps(hashes, sort_keys=True).encode()
    sig = hmac.new(VENDOR_SECRET, payload, hashlib.sha256).hexdigest()
    with open(MANIFEST, "w") as f:
        json.dump({"hashes": hashes, "sig": sig}, f, indent=2)


def check_integrity() -> tuple[bool, str]:
    try:
        with open(MANIFEST) as f:
            data = json.load(f)
    except FileNotFoundError:
        return False, "找不到 manifest.json,請先執行:python3 lictool.py build"

    payload = json.dumps(data["hashes"], sort_keys=True).encode()
    sig = hmac.new(VENDOR_SECRET, payload, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(sig, data["sig"]):
        return False, "manifest 被竄改(簽章不符)"

    for name, expected in data["hashes"].items():
        if _hash_file(os.path.join(HERE, name)) != expected:
            return False, f"檔案被修改:{name}"
    return True, "完整性檢查通過"
