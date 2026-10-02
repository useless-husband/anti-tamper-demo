# anti-tamper-demo — 自己動手做的防篡改系統(教學版)

> English: A hands-on, teaching-only anti-tamper / DRM demo written in pure-Python standard library. It reimplements the core ideas behind commercial protections (anti-debug, integrity self-check, machine-bound licensing, string obfuscation) so you can see how they work and why they are hard. The guide below is in Traditional Chinese.

這是一套用純 Python 標準函式庫做的「防篡改 / DRM」示範,把 Denuvo 這類商業防護
背後的核心技術各實作一遍,讓你真正理解它們怎麼運作、又為什麼難。

## 四層防護

| 層 | 檔案 | 做什麼 |
|----|------|--------|
| 1. 反除錯 | `antidebug.py` | 問核心「我有沒有被除錯器 trace?」(macOS sysctl P_TRACED)+ 執行時間差偵測 |
| 2. 完整性 | `integrity.py` | 執行時重算自己每個受保護檔案的 SHA-256,和「簽章過的清單」比對,被改就拒跑 |
| 3. 授權   | `license.py`   | 授權 = 用廠商密鑰對「機器指紋 + 到期日」做 HMAC 簽章;綁機器、防偽造、會過期 |
| 4. 混淆   | `obfuscation.py` | 把敏感字串用 XOR 藏起來,`strings` 指令看不到明文 |

其他檔案:
- `machine_id.py` — 算這台機器的硬體指紋
- `secret.py`     — 廠商密鑰(⚠️ 全系統最脆弱處,見下)
- `lictool.py`    — 廠商工具:建立完整性清單、簽發授權
- `app.py`        — 受保護的示範程式,執行時依序過四層

## 怎麼跑

```bash
cd ~/anti-tamper-demo
python3 lictool.py build      # ① 廠商出貨前:建立完整性清單 manifest.json
python3 lictool.py issue 30   # ② 使用者付費後:簽發這台機器 30 天的授權 license.key
python3 app.py                # ③ 執行,四層全過才會跑真正功能
```
> 註:`license.key` 與 `manifest.json` 都是上面指令在本機產生的生成物(`license.key` 還綁你這台機器),所以**不在本倉庫**。clone 下來後照上面 ① ② 跑一次,就會自己產生。


> 注意:每次你改了任何一個受保護檔案(例如 antidebug.py),
> 都要重新 `python3 lictool.py build`,否則完整性檢查會擋。

## 自己試著破解它(學習重點)

- 改 `app.py` 一個字 → 直接跑 → 第 2 層「完整性」擋下。
- 把 `license.key` 亂改 / 用過期授權 → 第 3 層「授權」擋下。
- 用 lldb / gdb 掛上去跑 → 第 1 層「反除錯」偵測到。

## 最重要的一課:密鑰就是整條防線的命門

`secret.py` 裡的密鑰是**明文**。攻擊者只要打開它、拿到密鑰,就能:
- 竄改程式後,自己重算 `manifest.json` 的簽章 → 騙過完整性檢查;
- 自己簽發假授權 → 騙過授權驗證。

這是**刻意留的**,讓你看到防護真正的難點:不是「加不加檢查」,而是
「怎麼把密鑰和驗證邏輯藏到別人挖不出來」。這正是 Denuvo / VMProtect
用「程式碼虛擬化混淆」在燒大錢解決的問題。

## 想往「真的更強」走,下一步是什麼

1. **改用原生程式(C / C++ / Rust)**:Python 是 bytecode,太好逆向。真正的防護一定是原生碼。
2. **程式碼虛擬化混淆**:把關鍵邏輯編譯成自訂虛擬機的指令(VMProtect / Themida 在做的),Python 版可先用 PyArmor 體驗。
3. **把密鑰搬離本機**:改成「線上授權」——關鍵驗證放在你的伺服器,本機不存密鑰(這是現代 DRM 的主流)。
4. **多點散佈檢查**:把檢查藏在程式各處、隨機時間觸發,讓人無法一次拔光。
5. **反虛擬機 / 反除錯升級**:偵測 VM、偵測記憶體被 dump、偵測 hook。

要繼續做哪一項(我建議先做第 3 項「線上授權」,概念最實用),跟我說即可。
