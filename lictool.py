"""lictool.py — 廠商工具(模擬 Denuvo 廠商端 / 授權伺服器)。

用法:
  python3 lictool.py build         建立/更新完整性清單 manifest.json
  python3 lictool.py issue [天數]  對「這台機器」簽發授權,預設 30 天

正常情況:build 由開發者在出貨前做一次;issue 是使用者付費後由廠商伺服器簽發。
這裡為了教學,兩個都放在同一支工具、在本機執行。
"""
from __future__ import annotations
import sys
import time

from integrity import build_manifest
from license import issue_license
from machine_id import machine_id

LICENSE_FILE = "license.key"


def main() -> None:
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == "build":
        build_manifest()
        print("✅ 已建立 manifest.json(完整性清單)")
    elif cmd == "issue":
        days = int(sys.argv[2]) if len(sys.argv) > 2 else 30
        expires = int(time.time()) + days * 86400
        with open(LICENSE_FILE, "w") as f:
            f.write(issue_license(expires))
        print(f"✅ 已簽發授權給機器 {machine_id()[:16]}…,有效 {days} 天")
        print(f"   授權已寫入 {LICENSE_FILE}")
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
