<p align="center">
  <img src="assets/logo.png" width="128" height="128" alt="Short Drama Studio logo">
</p>
<h1 align="center">Short Drama Studio</h1>
<p align="center"><strong>短劇工作室 · 從一句靈感，到你想交付的那一步。</strong></p>
<p align="center">
  <a href="README.md">简体中文</a> · <a href="README.zh-TW.md">繁體中文</a> · <a href="README.en.md">English</a>
</p>
<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-9b8afb" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/Python-3.9%2B-39c5cf" alt="Python 3.9 or newer">
  <img src="https://img.shields.io/badge/Skill_%2B_MCP-local-e18bd5" alt="Skill and local MCP">
  <a href="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml"><img src="https://github.com/Yang9725/short-drama-studio/actions/workflows/check.yml/badge.svg" alt="Offline verification"></a>
</p>
<p align="center"><a href="#一分鐘開始">開始使用</a> · <a href="#選擇你的製作方式">製作方式</a> · <a href="#在哪些平台使用">平台接入</a> · <a href="INSTALL.md">AI 安裝說明</a></p>

---

把編劇、導演、美術、分鏡、聲音、剪輯與品質檢查的方法，裝進你熟悉的 AI 工具。

**只寫劇本、準備影片平台製作包，或繼續生成素材並剪輯成片——由你決定。** 角色按需啟用，模型由你選擇，專案進度儲存在本機。

## 一分鐘開始

### ① 把這句話傳給你的 AI

複製整段，傳送到具備本機執行能力的 Agent 輸入框：

```text
請讀取 https://github.com/Yang9725/short-drama-studio/blob/main/INSTALL.md ，依我目前使用的平台安裝短劇工作室 Skill 和 MCP，預設使用目前平台模型；需要時我再自訂模型。請檢查安裝與載入結果；如需匯入或目前入口不支援安裝，請明確說明。
```

平台需要能讀取 GitHub、執行本機命令並寫入設定；部分入口需要確認、匯入或重新啟動。一般網頁聊天不能據此自動安裝。請參閱[平台接入](#在哪些平台使用)。

### ② 直接使用目前平台模型

安裝並載入後，目前對話模型就能按階段完成劇本、人物設定、分鏡與提示詞，無須重複設定文字模型。角色按需工作，不預設啟動八個獨立 Agent。

想單獨指定模型或調整角色開關時，對 AI 說「開啟短劇工作室模型設定」。可以設定預設自訂服務，也可讓部分角色繼續使用目前平台模型。既有自訂設定會保留。

預設安裝不需要開啟瀏覽器。只有你要求設定模型時才開啟一次；重複請求不會連續彈出視窗。頁面關閉後，可以說「重新開啟短劇工作室模型設定」。

安裝助手會告訴你：哪些角色使用目前對話模型、哪些已自訂或關閉，以及圖片、影片、語音是否可用。無須理解設定檔，也可以隨時說「查看短劇工作室模型安排」。

<details>
<summary><strong>想換自己的模型？依這三步操作</strong></summary>

1. 對 AI 說「開啟短劇工作室模型設定」，開啟助手提供的本機頁面。
2. 點「添加文字服务」，填寫服務網址、模型名稱及 API Key。這三項資料從你選擇的服務商控制台取得，金鑰只填在設定頁。
3. 全部切換：選擇預設使用「自定义 API 模型」及對應服務；只換單一角色：在該角色選「自定义 API」與服務。最後點「保存设置」。

恢復時選「当前平台模型」並儲存。角色開關與圖片、影片、語音服務分別設定；不清楚的欄位可以詢問助手，請勿將金鑰傳到聊天中。設定頁目前使用簡體中文，以上按鈕名稱與實際頁面一致。

</details>

**使用平台模型遵循平台本身的計費與額度，儲存設定不會呼叫模型。** 金鑰儲存在本機檔案或你指定的環境變數中，不會上傳至 GitHub；呼叫模型時用於連線至你選擇的供應商。請勿將金鑰傳到聊天中。

### ③ 說出你的製作需求

```text
製作一部30秒直式溫情漫劇，兩名成年角色，一個場景。
只做到影片生成前，交付劇本、人物設定、逐鏡腳本、影片提示詞和參考圖需求。
我會自行到影片平台生成。
```

## 選擇你的製作方式

| 你想完成什麼 | 啟用哪些能力 | 獲得什麼 |
| :--- | :--- | :--- |
| **寫一個好故事** | 編劇，以及需要的製片、審核角色 | 劇本、對白與節奏安排 |
| **到影片平台製作** | 需要的編劇、導演、美術、分鏡角色 | 人物與場景設定、逐鏡腳本、提示詞、參考圖需求 |
| **在工作室完成影片** | 所需角色 + 自備媒體服務，或匯入既有素材 | 生成素材、聲音、字幕與剪輯匯出 |

不必一次啟用全部角色。有圖片模型，就使用圖片生成；沒有影片 API，也能在外部平台生成後匯入素材，繼續製作。

```mermaid
flowchart LR
    A[一句需求] --> B[劇本與角色]
    B --> C[分鏡與提示詞]
    C --> D[製作包交付]
    C --> E[生成或匯入素材]
    E --> F[聲音 · 字幕 · 剪輯]
    F --> G[檢查與影片交付]
```

## 為什麼這樣製作

| 能力 | 對你的幫助 |
| :--- | :--- |
| **角色按需工作** | 一位協調者依階段載入專業方法，不預設建立八個常駐聊天 |
| **模型自由指派** | 不綁定供應商；為不同角色選擇合適的文字模型 |
| **專案可以接續** | 儲存鏡號、參考版本、採用素材與進度，支援局部修改 |
| **程式處理重複操作** | 工具負責下載、媒體檢查、轉碼與合成 |
| **用量如實記錄** | 區分 token 與媒體費用；無法取得的用量維持未知 |

透過按需讀取與檔案交接減少重複上下文；**實際節省多少 token，仍需在相同品質下測量。**

## 在哪些平台使用

| 接入方式 | 平台 | 目前範圍 |
| :--- | :--- | :--- |
| **提供安裝適配** | WorkBuddy、Kimi Code、DeepSeek Harness、Codex、Qwen Code、iFlow、Qoder CLI、CodeBuddy CLI / IDE | 自動產生或合併對應設定；用戶端連線仍需實際確認 |
| **匯入 MCP 設定** | TRAE / TRAE CN、Cherry Studio | 提供匯入材料；依用戶端操作完成接入 |
| **電腦版外掛套件** | 豆包 | 已產生 CLI 連接器外掛，尚未上架豆包商店或完成用戶端驗收 |

Qoder CLI 包含中國版與國際版。平台名稱指對應的 Agent、CLI 或 IDE 入口，不表示同名網頁聊天都支援安裝。

新平台已進行隔離設定檢查，WorkBuddy 已驗證技能列表辨識；**尚未逐一完成各平台的真實成片驗收。**

[查看完整平台參數、安裝路徑與驗證狀態 →](adapters/COMPATIBILITY.md)（簡體中文）

## 模型與費用，由你掌握

- **文字**：預設使用目前平台對話模型；可選相容 Chat Completions 的自訂 API，八角色可獨立選擇。
- **圖片 / 語音**：優先使用目前對話實際可用的生成工具；也可自訂相容 Images Generations / Audio Speech 的服務或非同步閘道。
- **影片**：火山方舟影片任務 API，或本專案非同步閘道；也可匯入外部生成結果。
- **付費生成**：依使用者有效授權與預算執行。設定模型不會自動開始生成。

API 相容性取決於選用的供應商與實際型號。同步圖片、語音與方舟影片的預算保留，無法強制限制供應商扣款；最終費用以供應商帳單為準。

[模型設定與 API 說明 →](short-drama-studio/references/models.md)（簡體中文）

<details>
<summary><strong>手動安裝與執行需求</strong></summary>

```sh
git clone https://github.com/Yang9725/short-drama-studio.git
cd short-drama-studio
python3 install.py --platform workbuddy
```

將 `workbuddy` 換成[目前平台參數](adapters/COMPATIBILITY.md)。需要 Python 3.9+；媒體合成另需 FFmpeg / FFprobe。具備 libass 的 FFmpeg 可以燒錄字幕，否則提供外掛 SRT。

GitHub 用於分發原始碼，本機 MCP 與媒體處理在使用者電腦執行，本機模式無須部署公網伺服器。模型請求會傳送至使用者設定的服務。

安裝程式修改設定前先備份，保留其他項目；發現本機修改過的技能時停止覆寫。DeepSeek 缺少目標 profile 時只準備 CLI 與接入材料。僅支援 MCP 的用戶端可先呼叫 `studio_guide` 讀取製作方法。

設定：`~/.short-drama-studio/config.json`。金鑰：本機 `secrets.json`（權限 0600）或環境變數。再次設定時可對 AI 說「開啟短劇工作室模型設定」。

</details>

## 目前能做到哪裡

已驗證模擬 API、合成素材到 MP4 的工具鏈；這不等於真實短劇品質驗收。影片交付需要技術檢查與實際觀看、聽審。目前支援直接剪接、逐鏡音軌、配樂與字幕，尚未內建口型修正、複雜轉場或自動發布。

尚未設定生成服務時，可以完成使用者選擇的劇本或製作包；不會用測試畫面冒充成片。

## 繼續了解

| 面向使用者 | 面向開發者與 Agent |
| :--- | :--- |
| [平台接入與驗證範圍](adapters/COMPATIBILITY.md) | [AI 安裝入口](INSTALL.md) |
| [模型與金鑰設定](short-drama-studio/references/models.md) | [Skill 入口](short-drama-studio/SKILL.md) · [工具參數](short-drama-studio/references/tools.md) |
| [原創劇本範例](examples/script.md) | [工具鏈檢查](verification/check.py) · [適配檢查](verification/adapters_check.py) |

詳細製作參考文件與設定介面目前仍為簡體中文。此頁提供繁體中文介紹，不表示所有隨附資源都已完成在地化。

---

<p align="center"><strong>讓創作依你的節奏前進。</strong><br>Short Drama Studio · <a href="LICENSE">MIT License</a></p>

原創程式碼與製作方法採用 MIT 授權。作品素材、模型輸出與第三方服務的使用條件由使用者確認。圖示由專案維護者提供。
