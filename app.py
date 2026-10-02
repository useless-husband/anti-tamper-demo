#!/usr/bin/env python3
"""app.py — 受保護的示範程式 (the protected application)。

執行時會依序過四層檢查,全部通過才跑「真正的功能」。
把這些檢查想成散佈在程式裡的關卡;真實產品會把它們藏得更散、更難一次拔掉。
"""
from __future__ import annotations
import sys

from antidebug import is_debugger_present
from integrity import check_integrity
from license import verify_license
from obfuscation import reveal

LICENSE_FILE = "license.key"

# 受保護的「真正內容」——經過 XOR 混淆,檔案裡看不到明文。
_SECRET = [188, 219, 247, 191, 204, 198, 123, 188, 211, 218, 188, 198, 211, 179,
           194, 232, 178, 247, 237, 179, 217, 231, 179, 218, 192, 179, 219, 212,
           190, 224, 220, 118, 190, 231, 250, 188, 247, 249, 191, 198, 242, 191,
           197, 237, 178, 251, 214, 188, 247, 249, 189, 211, 210, 188, 212, 210,
           188, 246, 208, 189, 192, 222, 191, 244, 214, 188, 207, 238, 191, 208,
           197, 178, 217, 231, 185, 218, 216]


def guard() -> None:
    """四層防護。任何一層失敗就直接結束程式。"""
    # 第 1 層:反除錯
    dbg, msg = is_debugger_present()
    print(f"[1/4] 反除錯   … {msg}")
    if dbg:
        sys.exit("⛔ 偵測到除錯器,停止執行。")

    # 第 2 層:完整性檢查(程式有沒有被改過)
    ok, msg = check_integrity()
    print(f"[2/4] 完整性   … {msg}")
    if not ok:
        sys.exit("⛔ 程式被竄改,停止執行。")

    # 第 3 層:授權驗證(有沒有這台機器的有效授權)
    try:
        with open(LICENSE_FILE) as f:
            lic = f.read().strip()
    except FileNotFoundError:
        sys.exit("⛔ 找不到授權檔 license.key,請先執行:python3 lictool.py issue")
    ok, msg = verify_license(lic)
    print(f"[3/4] 授權     … {msg}")
    if not ok:
        sys.exit("⛔ 授權無效,停止執行。")

    # 第 4 層:解開混淆過的內容
    print("[4/4] 混淆     … 解鎖受保護內容")


def real_program() -> None:
    unlocked = reveal(_SECRET)  # 執行到這裡才把明文還原到記憶體
    print("\n===============================")
    print(unlocked)
    print("===============================")


if __name__ == "__main__":
    guard()
    real_program()
