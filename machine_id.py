"""machine_id.py — 產生這台機器的硬體指紋 (machine fingerprint)。

概念:授權要「綁機器」,就得先有辦法認出這台機器。
我們把幾個硬體/系統特徵組起來,算一個雜湊值當作機器 ID。
"""
from __future__ import annotations
import hashlib
import platform
import subprocess
import uuid


def _mac_hardware_uuid() -> str:
    """在 macOS 上取得硬體 UUID(最穩定的機器識別)。取不到就回空字串。"""
    try:
        out = subprocess.check_output(
            ["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"],
            stderr=subprocess.DEVNULL, text=True, timeout=5,
        )
        for line in out.splitlines():
            if "IOPlatformUUID" in line:
                return line.split('"')[-2]
    except Exception:
        pass
    return ""


def machine_id() -> str:
    parts = [
        platform.system(),      # 作業系統,例如 Darwin
        platform.machine(),     # CPU 架構,例如 arm64
        str(uuid.getnode()),    # 網卡 MAC 位址(轉成數字)
        _mac_hardware_uuid(),   # macOS 硬體 UUID
    ]
    raw = "|".join(parts)
    return hashlib.sha256(raw.encode()).hexdigest()


if __name__ == "__main__":
    print(machine_id())
