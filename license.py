"""license.py — 授權金鑰的產生與驗證。

做法:授權 = 用廠商密鑰對「機器 ID + 到期日」做 HMAC 簽章。
  - 廠商(lictool.py)拿密鑰簽出授權,交給使用者。
  - 程式執行時重新算一次簽章,對得起來才放行。
使用者沒有密鑰,所以改不了到期日、也偽造不出別台機器的授權。
"""
from __future__ import annotations
import base64
import hashlib
import hmac
import json
import time

from secret import VENDOR_SECRET
from machine_id import machine_id


def _sign(payload: bytes) -> str:
    return hmac.new(VENDOR_SECRET, payload, hashlib.sha256).hexdigest()


def issue_license(expires_epoch: int, mid: str | None = None) -> str:
    mid = mid or machine_id()
    body = {"machine": mid, "expires": expires_epoch}
    payload = json.dumps(body, sort_keys=True).encode()
    token = {"body": base64.b64encode(payload).decode(), "sig": _sign(payload)}
    return base64.b64encode(json.dumps(token).encode()).decode()


def verify_license(license_str: str) -> tuple[bool, str]:
    try:
        token = json.loads(base64.b64decode(license_str))
        payload = base64.b64decode(token["body"])
        if not hmac.compare_digest(_sign(payload), token["sig"]):
            return False, "簽章不符(授權被竄改或不是本廠商簽發)"
        body = json.loads(payload)
        if body["machine"] != machine_id():
            return False, "這份授權不是給這台機器的"
        if time.time() > body["expires"]:
            return False, "授權已過期"
        return True, "授權有效"
    except Exception as e:
        return False, f"授權格式錯誤:{e}"
