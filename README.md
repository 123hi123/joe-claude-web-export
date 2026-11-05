# Claude Web Export Viewer

> 一個單檔 HTML 的 Claude.ai 資料匯出檢視器 —— 離線、隱私、開箱即用。
>
> **🌐 線上直接用:https://123hi123.github.io/joe-claude-web-export/**   (資料同樣只在你的瀏覽器處理,不經任何伺服器)

[English](#english) | [繁體中文](#繁體中文)

![對話檢視(淺色)](docs/screenshots/04-detail-light.png)

<p align="center">
  <img src="docs/screenshots/05-detail-dark.png" width="49%" alt="深色模式">
  <img src="docs/screenshots/02-manifest-guide.png" width="49%" alt="manifest 一鍵下載引導">
</p>

---

## 繁體中文

### 這是什麼?

Claude.ai 的「匯出資料」功能會給你一堆 `.zip` 和 JSON 檔案,直接打開全是天書。
這個工具就是一個 **單一 HTML 檔案**,用瀏覽器打開、把匯出檔拖進去,你的所有對話立刻變成一個漂亮、可搜尋、可收藏的閱讀介面。

- 🔒 **100% 本地處理** —— 沒有伺服器、不上傳任何資料,斷網也能用
- 📦 **單一檔案** —— 下載 `index.html` 就是完整程式,免安裝
- 📋 **看得懂新版 manifest** —— Claude 新版分卷匯出只給你一張「下載清單」,本工具會直接列出所有分卷連結,**一鍵在瀏覽器打開全部下載**
- 💬 對話瀏覽:思考過程、工具調用、附件、LaTeX 數學式全都正常顯示
- 🔍 全域搜尋 / ⭐ 收藏與標籤 / 🌙 深色模式 / 📊 使用統計
- 📂 也能瀏覽 Claude Code 本地會話(`~/.claude/projects`)

### 怎麼用?

#### 第一步:跟 Claude 要你的資料

1. 打開 [claude.ai](https://claude.ai) → 點左下角頭像 → **Settings(設定)**
2. 進入 **Privacy(隱私)** → **Export data(匯出資料)**
3. 稍等幾分鐘,你的信箱會收到下載連結(或直接拿到一個 `manifest-….json`)

#### 第二步:打開檢視器

下載本專案的 [`index.html`](./index.html),用任何現代瀏覽器打開(雙擊即可)。

#### 第三步:把檔案拖進去

| 你拿到的東西 | 怎麼辦 |
|---|---|
| `conversations.json` 或匯出 `.zip` | 直接拖進頁面,馬上能看 |
| `manifest-….json`(新版分卷匯出) | 拖進頁面 → 會列出所有分卷的下載連結 → 按 **「🚀 一鍵打開全部下載連結」** → 下載完把 zip 拖回頁面 |

> **注意**:manifest 裡的下載連結需要你已登入 claude.ai,且**每條連結只能用一次**。如果連結失效,回設定頁重新發起匯出即可。
> 第一次按「全部打開」時瀏覽器可能會攔截彈出視窗,允許之後再按一次就好。

#### 之後呢?

資料可以選擇快取在瀏覽器本地(IndexedDB),下次打開免重新匯入;也可以選「僅本次使用」,關頁即忘。

### 隱私

這個工具沒有後端。你的對話資料從頭到尾只存在於你的瀏覽器裡,原始碼就在這一個 HTML 檔案裡,歡迎審閱。

### 授權與致謝

本專案是 [crownleo/ClaudeViewer](https://github.com/crownleo/ClaudeViewer)(© crownleo,GPL-3.0)的衍生作品,依 GPL-3.0 開源。
在原作基礎上:重新設計了整套前端介面、新增 manifest 分卷匯出引導與一鍵下載、支援分卷檔名解析等。

---

## English

### What is this?

Claude.ai's data export gives you a pile of zips and raw JSON. This tool is a **single HTML file**: open it in a browser, drop your export in, and all your conversations become a beautiful, searchable, offline reading interface.

- 🔒 **100% local** — no server, nothing uploaded, works offline
- 📦 **Single file** — `index.html` is the whole app
- 📋 **Understands the new manifest format** — new-style Claude exports hand you a "download list" instead of data; this tool lists every batch link and **opens them all in one click**
- 💬 Full conversation rendering: thinking blocks, tool calls, attachments, LaTeX
- 🔍 Global search / ⭐ favorites & tags / 🌙 dark mode / 📊 usage stats
- 📂 Can also browse local Claude Code sessions (`~/.claude/projects`)

### Usage

1. **Request your export**: claude.ai → Settings → Privacy → Export data. You'll receive download links by email (or a `manifest-….json`).
2. **Open the viewer**: download [`index.html`](./index.html) and open it in any modern browser.
3. **Drop your files in**:
   - `conversations.json` or export `.zip` → renders immediately.
   - `manifest-….json` → the viewer lists all batch download links; hit **"Open all"**, download the zips (requires being logged in to claude.ai; each link works once), then drop the zips back in.

Data can optionally be cached locally in your browser (IndexedDB) so you don't have to re-import next time.

### License & Credits

A derivative work of [crownleo/ClaudeViewer](https://github.com/crownleo/ClaudeViewer) (© crownleo, GPL-3.0), released under GPL-3.0.
On top of the original: a fully redesigned interface, manifest guidance with one-click batch downloads, and split-archive filename support.

---

### 進階:打包「開檔即看」的個人封存檔

把解壓後的各分卷放在同一資料夾,執行:

```bash
python3 tools/pack_archive.py <解壓資料夾> my-archive.html
```

會產出一個把**你的全部資料內嵌**的單一 HTML——打開即看,無需再匯入(含 design chats 與新版記憶檔轉換)。適合私人備份,請勿公開分享(內含你的對話內容)。
