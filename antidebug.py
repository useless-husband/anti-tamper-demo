"""antidebug.py — 反除錯偵測 (anti-debugging)。

用兩種方法互補:
  1) macOS 系統呼叫 sysctl:直接問核心「我這個程序有沒有被除錯器 trace?」
     這是 Apple 官方範例 AmIBeingDebugged 用的方法。
  2) 時間差偵測:量一小段程式跑多久;被除錯器單步執行時會異常變慢。
"""
from __future__ import annotations
import ctypes
import os
import platform
import struct
import time

P_TRACED = 0x00000800


def _sysctl_being_debugged():
    """回傳 True/False;無法判斷時回傳 None。

    做法:向核心要這個程序的 kinfo_proc 結構,讀出裡面的 p_flag,
    檢查有沒有 P_TRACED 這個旗標。

    結構裡欄位的實際偏移量會因 macOS 版本/架構而不同,所以我們不寫死:
    先在結構裡「掃描」找出 p_pid(值一定等於我們自己的 pid)的位置,
    再往前 8 個位元組就是 p_flag(排列是 …p_flag(int) p_stat(char) p_pid…)。
    """
    if platform.system() != "Darwin":
        return None
    try:
        libc = ctypes.CDLL("libc.dylib", use_errno=True)
        CTL_KERN, KERN_PROC, KERN_PROC_PID = 1, 14, 1
        mib = (ctypes.c_int * 4)(CTL_KERN, KERN_PROC, KERN_PROC_PID, os.getpid())
        buf = ctypes.create_string_buffer(1024)
        size = ctypes.c_size_t(len(buf))
        if libc.sysctl(mib, 4, buf, ctypes.byref(size), None, 0) != 0:
            return None
        raw = buf.raw[: size.value]
        mypid = os.getpid()
        # 掃描找 p_pid 的偏移(前 80 bytes 內)
        pid_off = None
        for off in range(8, min(len(raw), 80) - 4):
            if struct.unpack_from("<i", raw, off)[0] == mypid:
                pid_off = off
                break
        if pid_off is None:
            return None
        p_flag = struct.unpack_from("<i", raw, pid_off - 8)[0]
        return bool(p_flag & P_TRACED)
    except Exception:
        return None


def _timing_suspicious() -> bool:
    """被單步除錯時,這段幾乎不花時間的迴圈會慢得離譜。"""
    start = time.perf_counter()
    x = 0
    for i in range(100000):
        x += i
    return (time.perf_counter() - start) > 0.5


def is_debugger_present() -> tuple[bool, str]:
    via_sysctl = _sysctl_being_debugged()
    if via_sysctl is True:
        return True, "偵測到除錯器(sysctl P_TRACED)"
    if _timing_suspicious():
        return True, "偵測到除錯器(執行時間異常)"
    detail = "sysctl 正常" if via_sysctl is not None else "sysctl 不可用,僅用時間差"
    return False, f"未偵測到除錯器({detail})"
