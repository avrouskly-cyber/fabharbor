# FabHarbor · 智造港 — UI 設計原型與點菜式自選工作台

> **由一粒元器件，到一座智慧工廠。** · *From a single component to a smart factory.*
> 把原站 `open-hardware-bom`（MIT 開源硬體零件價格庫）獨立探索為 **FabHarbor · 智造港** 的智慧工廠互動介面。
> 本目錄只放**單文件、離線可跑**的靜態 HTML 原型、設計菜單與高清截圖；絕不改動 `design/` 以外的任何檔案。

---

## ⭐ v3 最新主推薦：結構級差異「4 流派 × 3 骨架 × 4 角色」UI Studio (`design/ui-studio-v3`)

- **分支**：`design/ui-studio-v3`
- **主工作台**：[`design/ui-studio.html`](./ui-studio.html)（單文件離線可跑，支援 `python3 -m http.server` 與 `file://` 直接開啟）
- **完整圖文點菜目錄與分支深化指引**：[`design/UI-CATALOG.md`](./UI-CATALOG.md)
- **v3 徹底解決 v2 視覺趨同問題**：做到「縮圖一眼可辨 4 套完全不同的設計語言、3 種完全不同的應用骨架與 4 大角色專屬作業區」，同時 100% 沿用 FabHarbor 原站色板並支援淺色／深色／跟隨系統三態與繁中／EN 雙語。

### 三大同框標註對比海報

#### 1. 四大設計流派對比（`G2 Magic Bento` / `G1 Geist Linear` / `G3 Tremor SCADA` / `G4 Glass Spatial`）
![FabHarbor UI Studio v3 四大設計流派對比海報](screenshots/compare-4-styles.png)

#### 2. 三種應用骨架對比（`L1 1080p 大屏指揮艙` / `L2 現代側欄三欄工作台` / `L3 便當盒敘事展廳`）
![FabHarbor UI Studio v3 三種應用骨架對比海報](screenshots/compare-3-layouts.png)

#### 3. 四大業務角色場景對比（`R1 對外展示` / `R2 供應鏈採購` / `R3 開發者工程` / `R4 後台管理`）
![FabHarbor UI Studio v3 四大角色場景對比海報](screenshots/compare-4-roles.png)

### v3 場景快速對照與獨立分支深化指引

| 維度 | 代號與名稱 | 適用場景 | 獨立深化分支 |
|---|---|---|---|
| **流派** | `G2 · Magic Bento`（預設） | 政府考察大屏、展廳主視覺 | `style/g2-magic-bento` |
| **流派** | `G1 · Geist / Linear` | 精密線框、工程規格表、無干擾技術介面 | `style/g1-geist-linear` |
| **流派** | `G3 · Tremor / Grafana SCADA` | 工廠中控牆幕、高密度遙測與告警監控 | `style/g3-tremor-telemetry` |
| **流派** | `G4 · Glass Spatial` | 白底貴賓簡報、創科展覽空間畫廊 | `style/g4-glass-spatial` |
| **骨架** | `L1 · 1080p 大屏指揮艙`（預設） | 考察電視牆與中控室一屏總覽 | `layout/l1-kiosk-command-deck` |
| **骨架** | `L2 · 現代側欄三欄工作台` | 採購核價、工程研發與後台日常作業 | `layout/l2-sidebar-workbench` |
| **骨架** | `L3 · 便當盒敘事展廳` | 對外發布、領導匯報投影與平板導覽 | `layout/l3-editorial-showcase` |
| **角色** | `R1 gov` / `R2 supply` / `R3 dev` / `R4 admin` | 參觀展示／批量試算 CSV／AI 拆解＋PCB 14 問／6 工位稽核 | 透過 `?role=gov\|supply\|dev\|admin` 即時切換 |

```bash
# 本地預覽 v3 工作台（建議使用 http.server 以啟用真 GLB 模型載入）
python3 -m http.server 8080
# 瀏覽：http://localhost:8080/design/ui-studio.html
```

---

<details>
<summary>查看 v2 歷史紀錄（<code>design/ui-studio-v2</code>）</summary>

- **分支**：`design/ui-studio-v2`
- **歷史截圖**：`design/screenshots/v2-*.png`

</details>

---

## 第 1 輪原型對比保留（`design/schemes`）

- 原型檔案：
  - [`scheme-a-command-deck.html`](./scheme-a-command-deck.html) — 方案 A「指揮艙 · Command Deck」
  - [`scheme-b-open-factory.html`](./scheme-b-open-factory.html) — 方案 B「透明工廠 · Open Factory」
  - [`scheme-c-pulse-line.html`](./scheme-c-pulse-line.html) — 方案 C「脈動產線 · Pulse Line」
- 截圖：`design/screenshots/scheme-{a,b,c}-*.png`（每套 1920×1080、1440×900 與 390×844 手機自檢圖）

---

## 1. 三套方案一眼看懂

| 維度 | 方案 A · 指揮艙 Command Deck | 方案 B · 透明工廠 Open Factory | 方案 C · 脈動產線 Pulse Line |
|---|---|---|---|
| 一句話 | 深色智慧工廠控制台大屏，一屏掌握全局 | 明亮雜誌式資訊圖表，把製造攤開來看 | 敘事式滾動展覽，由上而下像看一場展 |
| 預設主題 | 深色（可切淺色／跟隨系統） | 淺色（可切深色／跟隨系統） | 深色（可切淺色／跟隨系統） |
| 版型語言 | 三欄式 HUD 數據艙 + 角標面板 + 等寬字數字 | 大留白編輯排版、襯線大標、模組卡片、建築圖式平面圖 | 全幅粒子 Canvas + 巨型無襯線標題 + 左側章節軌 + 黏性滾動 |
| 首屏主視覺 | SVG 輸送帶、機械臂、流轉元件、掃描光束、五站點 | 原創扁平 SVG 廠房插畫：鋸齒屋頂、太陽能板、機械臂、流轉箱 | Canvas 粒子沿貝茲曲線流動 + 右側五段流水線卡片 |
| 五段流水線 | 首屏頂部的 5 段切換器，同步高亮 SVG 站點與閘門說明 | 首屏卡片底部的圓形節點軌，點擊切換下方編輯式詳情 | 首屏縱向階段清單（點擊高亮）+ 第 01 章滾動敘事黏性產線 |
| 數位孿生／看板 | 深色大屏：左工位列 + 中央俯視廠區平面 SVG + 右工位明細（即時指標、環形進度、sparkline、日誌） | 明亮建築平面圖：三廠區、六工位、物流动線、圖例與比例尺；右側明細卡 + 工位列表 | 蛇形「脈動線」SVG：6 工位沿曲線排開，滾動或點擊推進發光進度線與粒子；下方黏性明細卡 |
| 價格冊 | 深色資料面板：分類／狀態雙重 chips、卡片／列表切換 | 左側 sticky 篩選側欄 + 右側 3 欄大卡（襯線大價格） | 玻璃面板 + 4 欄深色卡片（頂部漸層光條）、雙重篩選、卡片／列表 |
| 整機 BOM | 左專案清單 + 右表格面板（合計／已計價／待核實三格） | 2×2 專案故事卡，每張攤開 BOM 表 | 4 個專案切換 tab + 寬幅玻璃面板（大合計 + 明細表） |
| 參觀模式（5 分鐘） | HUD 框架：頂部進度條 + 底部指揮艙字幕面板、定點聚光 | 明亮卡片：懸浮膠囊進度 + 底部白卡字幕、聚光框 | 電影字幕感：頂部細進度線 + 底部深色字幕卡、強聚光 |
| 氣質 | 精密、科技、控制室、適合大屏長駐 | 透明、親和、編輯感、適合政府匯報與媒體 | 沉浸、展覽、故事性、適合現場大屏導覽 |
| 最適合場合 | 董事長／政府考察的「智慧工廠大屏」第一眼震撼 | 報告文件、新聞稿配圖、對外透明度溝通、白底投影 | 展廳入口大屏、參觀動線、官方網站首頁敘事 |

三套方案**全部共享同一套原站色板**（見第 2 節），差別在版式、密度、動效與敘事方式；彼此沒有共用 CSS 或 JS，全部自包含、無 CDN、無網絡請求。

---

## 2. 品牌與色板（沿用原站 CSS 變數）

原站 `index.html` 的 `<style>` 定義了以下變數（淺色在 `:root`、深色在 `html[data-theme="dark"]`）。三套方案**直接沿用同名變數與數值**，沒有自創色系：

| Token | 淺色 | 深色 | 用途 |
|---|---|---|---|
| `--bg` | `#f4f6f5` | `#0e1316` | 頁面底色 |
| `--surface` | `#ffffff` | `#171e23` | 卡片／面板 |
| `--surface2` | `#eef2f0` | `#1f282f` | 次級面板、輸入、標籤底 |
| `--ink` | `#16211c` | `#edf3f0` | 主文字 |
| `--muted` | `#52625a` | `#a9bab1` | 次級文字 |
| `--line` | `#d9e1dc` | `#2a363e` | 邊框／分隔線 |
| `--accent` | `#0b7a6e` | `#2dd4bf` | 品牌主色（智能青綠） |
| `--accent-ink` | `#ffffff` | `#06231f` | 主色上的文字 |
| `--accent-soft` | `#e0f2ee` | `#123b35` | 主色淺底 |
| `--amber` / `--amber-soft` | `#9a5b00` / `#fdf0d7` | `#fbbf24` / `#3a2c07` | 注意、待覆核、公開參考 |
| `--red` / `--red-soft` | `#b3261e` / `#fdecea` | `#f87171` / `#3d1714` | 待核實／警示 |
| `--blue` / `--blue-soft` | `#1d4ed8` / `#e3ebfd` | `#93c5fd` / `#1b2c4d` | 資訊、連結、強調漸層 |
| `--glass` | `rgba(251,251,253,.72)` | `rgba(14,19,22,.72)` | 玻璃頂欄／面板 |
| `--shadow` / `--shadow-hover` | 同原站 | 同原站 | 陰影 |

各方案的色板用法：

- **A 指揮艙**：深色時以 `--bg` 為底、`--surface` 面板 + `--accent` 角標與發光；淺色時切到 `#f4f6f5` 控制室白底，保留等寬字儀表感。狀態以 `--accent`／`--amber`／`--red` 語義色表達。
- **B 透明工廠**：淺色時 `--surface` 白卡放在 `--bg` 上，以 `--accent-soft` 作插畫色塊、`--amber-soft`／`--blue-soft` 作點綴；深色時玻璃大標、深色平面圖、白字圖紙線條，整體同樣精緻（已截圖檢查平面圖對比度）。
- **C 脈動產線**：深色時近黑底 + 青綠→淺藍漸層標題 + Canvas 粒子；淺色時回到 `--bg` 紙白與深青主色，粒子自動切換為淺底低透明度版本。粒子顏色直接讀取 `--accent`／`--blue`／`--amber`，切換主題即時重繪。

**主題三態**：每套右上角都有「淺色 / 深色 / 跟隨系統」分段按鈕，沿用原站 `data-theme` 與 `data-theme-pref` 機制，監聽 `prefers-color-scheme`，並以 `localStorage` 記憶（方案 A：`fh-a-theme`、B：`fh-b-theme`、C：`fh-c-theme`）。

**語言切換**：預設繁體中文（香港場景），右上角 `EN / 繁中` 一鍵切換完整英文文案（含動態零件／BOM／工位／導覽字幕），以 `localStorage` 記憶（`fh-a-lang` / `fh-b-lang` / `fh-c-lang`），`document.documentElement.lang` 同步切換 `zh-Hant` / `en`。零件名、BOM 專案、工位描述、參觀導覽全部具備中英雙語。

---

## 3. 方案詳述

### 方案 A「指揮艙 · Command Deck」— `scheme-a-command-deck.html`

- **概念**：把 FabHarbor 做成一間智慧工廠的控制室。深色大屏、等寬字數據、細邊框角標、脈動「LIVE」指示，讓政府／董事長一坐下就看到「1215 項零件、1195 項已計價、89 項 Amazon 已核、66 件文檔級 3D、20 個實驗」。
- **佈局**：
  - 頂部：品牌 SVG 字標 + 導航（價格冊／整機 BOM／創意庫／實驗室／參觀模式）+ 主題三態 + 語言；第二行狀態列（系統運行、示範數據、產線節拍、時鐘）。
  - 首屏 `hero`：標題 + CTA；下方三欄 `.deck`：左欄 KPI 計數＋價格覆蓋率進度＋告警流＋資料摘要；中欄 5 段切換器 + 大型 SVG 產線（輸送帶、流轉方塊、機械臂、掃描光束、五站點）＋階段詳情＋即時節拍柱狀圖；右欄時鐘、OEE／良率／稼動率、Amazon 核價環形圖、6 工位速覽（可點擊跳轉）、事件日誌、資料源同步清單。
  - 02 數字孿生：左工位列表、中央廠區平面 SVG（U 型輸送帶、流動光點、6 個可點擊節點）、右工位明細（狀態、4 項即時指標、30 分鐘負載曲線、當前工單、上／下一工位）。
  - 03 零件價格冊、04 整機 BOM、05 創意庫＋實驗室、頁腳資料校準備註。
- **交互亮點**：KPI 滾動計數、SVG 產線元件流轉與機械臂擺動、點擊 5 段切換、工位 → 明細聯動、平面圖節點可鍵盤操作、即時指標每 1.8 秒模擬更新、價格冊雙重 chips + 卡片／列表切換 + 空狀態重設、BOM 專案切換、5 分鐘 HUD 參觀導覽（聚光、字幕、進度、上／下一站、暫停、跳站、Esc）。
- **優點**：第一眼最像「智慧工廠大屏」，資訊密度高、所有數字一屏可讀；深／淺色都保持專業感；1920×1080 首屏完整收合。
- **缺點／風險**：深色投影在白底會議室需切淺色；資訊量較大，手機上首屏需滾動；長時間觀看動效較多（已支援 `prefers-reduced-motion`）。
- **適合場合**：政府參觀考察主屏、應急指揮式展示、內部營運日報。
- **可帶入正式站**：KPI 資料口徑與「待核實不編價」文案、工位語義狀態色、三態主題切換器、聚光導覽引擎（可直接模組化）。

### 方案 B「透明工廠 · Open Factory」— `scheme-b-open-factory.html`

- **概念**：明亮、雜誌式、資訊圖表。用編輯排版（襯線大標、大留白、編號章節）與原創扁平插畫，把「硬體製造」講得透明、可親、可引用。
- **佈局**：
  - 頂部白色玻璃導覽列；首屏左文右圖（SVG 廠房插畫：鋸齒屋頂、太陽能板、倉庫門、機械臂、流轉箱、五站點標記），下方 5 格 KPI 帶，再接「五段流水線」卡片（圓形節點軌 + 編輯式詳情）。
  - 02 透明工廠平面圖：建築圖式 SVG（外牆、ZONE A/B/C、貨架、入口門弧、比例尺、指北針、虛線物流动線與流動光點、6 個工位節點）；右側工位明細卡（大字指標、趨勢、工單、導覽按鈕）＋工位列表。
  - 03 價格冊採左側 sticky 篩選欄（分類、價格狀態、視圖切換、重設）＋右側 3 欄卡片的雜誌版式；04 整機 BOM 為 2×2 專案故事卡，每張完整攤開 BOM 表；05 創意庫＋實驗室編輯跨頁（大數字 30／20、方法論引言）。
- **交互亮點**：插畫站點隨流水線階段點擊高亮；平面圖三廠區聯動（選中工位時所在 zone 也高亮）；工位節點 hover／focus；價格冊 chips 帶即時數量；列表／卡片視圖；實驗室小實驗可點選標記；5 分鐘明亮卡片式導覽。
- **優點**：白底最適合列印、投影、新聞稿與政府匯報；深色模式同樣完整精緻；資訊層級最清楚、閱讀舒適度最高；插畫原創且可延伸成品牌資產。
- **缺點／風險**：首屏的「大屏震撼」較 A 溫和；BOM 四卡全展開使頁面較長；深色模式下需注意 SVG 圖紙色彩（已修正並截圖驗證）。
- **適合場合**：政府匯報文件、官方網站首頁、媒體與合作夥伴介紹、白底投影。
- **可帶入正式站**：SVG 廠房插畫與平面圖、襯線大標與編輯網格、KPI 帶、BOM 故事卡、明暗雙主題的插畫色彩策略。

### 方案 C「脈動產線 · Pulse Line」— `scheme-c-pulse-line.html`

- **概念**：把網站當成一場展覽。全屏粒子流 + 巨型漸層標題開場，接著以 scrollytelling 推進：滾動時左側黏性產線與階段說明跟著閱讀前進，像看展一樣由「創意」走到「成品」。
- **佈局**：
  - 首屏：Canvas 粒子沿貝茲曲線流動作背景；左側巨型標題、導語、CTA；右側縱向五段流水線卡片（點擊高亮）；底部 KPI 玻璃帶 + 向下滾動提示；左側固定章節軌（00–05）。
  - 01 五段流水線：左側 sticky 脈動線 SVG（5 節點 + 流動光點）＋當前階段大卡；右側 5 個 tall step（每步 58vh），IntersectionObserver 依捲動位置切換。
  - 02 數字孿生：左側 6 個工位 tall step；右側 sticky 蛇形脈動線 SVG（6 節點沿曲線、漸層發光進度線、7 顆流動粒子）＋工位即時明細卡。滾動或點擊節點都可切換，並同步高亮左側工位。
  - 03 價格冊：玻璃面板、雙重 chips、4 欄卡片／列表；04 BOM：4 個專案 tab + 寬幅玻璃面板；05 創意庫與實驗室：大數字 30／20、可點選 lab chips。
- **交互亮點**：Canvas 粒子流（隨主題重取色、hero 離屏暫停）；滾動驅動的雙章節 scrollytelling；SVG 路徑進度以 `stroke-dashoffset` 平滑推進；粒子沿 `getPointAtLength` 流動；卡片 hover 漸層光條；實驗室 chip 標記；電影字幕式聚光導覽。
- **優點**：最沉浸、敘事性最強，適合現場大屏與官網首頁；滾動本身就是導覽，減少對按鈕的依賴；深淺主題粒子自動調色。
- **缺點／風險**：滾動敘事在手機上改為卡片堆疊（黏性視覺隱藏以保可讀性）；需要較多 JS 動效，低端裝置可關閉動效（已支援 `prefers-reduced-motion`）；若用戶不滾動，部分內容不會主動展示（由參觀模式補足）。
- **適合場合**：展廳入口大屏、政府參觀動線、品牌發布頁、需要「故事感」的場合。
- **可帶入正式站**：Canvas 粒子 hero、章節軌、scrollytelling 觀察器、蛇形脈動線可視化、電影字幕導覽。

---

## 4. 數據校準（全部取自本倉真實資料）

原型中的業務數字與樣本皆由倉庫資料實際數出，而非沿用任務示例中的舊數字：

| 指標 | 採用數值 | 來源／說明 |
|---|---|---|
| 零件總數 | **1,215** 項（全部帶實拍圖） | `data/parts.json` `meta.counts.parts` = 1215（實際陣列長度 1215） |
| 已計價 | **1,195** 項（98.4%） | `meta.counts.priced` = 1195；任務示例「601 項已計價」為舊數，已校正 |
| 待核實不編價 | **20** 項 | `meta.counts.unverified` = 20；`priceLow=null` |
| 淘寶登入實核價 | **25** 項 | `meta.counts.verified` = 25（`verified=true`） |
| Amazon 核心 100 已核 | **89** 項（截止 2026-12-23，匯率 7.15） | `meta.amazonCore` = {count:100, priced:89} |
| 文檔級 3D | **66** 件（模型索引 602） | `data/models.json` `meta.show3dCount` = 66、`models` 602 鍵（README 亦載 66 件） |
| 動手實驗室 | **20** 個實驗、**6** 個階段 | `lab.html` `<title>`：動手實驗室 · 20 個電子小實驗 |
| 整機 BOM 範例 | **25** 個；外部開源專案 **63** 個 | `data/projects.json` `examples` 25、`externalProjects` 63 |
| 創意點子 | **30** 個 | `data/ideas.json` `ideas` 30 |

- **價格冊樣本（12 件，三套方案相同）**：ESP32-S3 開發板、ESP32-CAM、樹莓派 Raspberry Pi 5、Seeed XIAO ESP32S3 Sense、M5Stack CoreS3、Arduino Uno R4 WiFi、LD2410 毫米波雷達、INMP441 麥克風模組、SG90 舵機、MG90S 舵機（待核實）、0.96 寸 OLED 顯示屏、18650 鋰電池＋TP4056 充電模組。每件名稱、規格、分類、價格區間、核價狀態與 Amazon 美元價均取自 `data/parts.json`（繁體中文／英文為介面翻譯）。
  - 狀態分佈：淘寶實核 8（ESP32-S3、ESP32-CAM、XIAO Sense、LD2410、INMP441、SG90、OLED、18650）、公開參考 2（Pi 5、CoreS3）、廠商標價 1（Arduino Uno R4 WiFi）、待核實 1（MG90S）。
- **整機 BOM 樣本（4 件）**：BirdNETMic 陽台聽鳥站（¥13.38–24.6，2/3 已計價、1 待核實）、桌面 AI 小助手（¥58.7–97，5/5 已計價）、樹莓派 5 本地 AI 家庭中樞（¥680–860，2/2 已計價）、AI 翻譯／提詞智能眼鏡（合計待核實、1 待核實）。合計只算已計價項，待核實不計入、不編價。
- **創意庫樣本（4 件）**與 **實驗室 8 個示例實驗名稱**取自 `data/ideas.json`／`lab.html` meta 描述（LED 限流、舵機脈寬、上拉下拉、去抖、PWM、MOSFET 續流、H 橋、聖誕樹點燈）。
- **即時模擬數據聲明**：產線節拍、工位溫度／產出／良率／稼動率、負載曲線、時鐘、粒子與告警皆為**原型演示模擬**，三套在頁面／面板／頁腳均有明示「模擬／示範數據」，不冒充真實工廠運行。所有業務數字（1215／1195／89／66／20…）為靜態校準值。

### 需求覆蓋對照

| 需求區塊 | 方案 A | 方案 B | 方案 C |
|---|---|---|---|
| 1. 頁首 logo/導航/主題/語言 | ✓ | ✓ | ✓（另加左側章節軌） |
| 2. 首屏主視覺 + KPI 滾動計數 + 五段流水線可點擊 | ✓ SVG 產線 + 機械臂 + 流轉元件 | ✓ 原創 SVG 廠房插畫 + 五站點 | ✓ Canvas 粒子 + 五段卡片 + 滾動章節 |
| 3. 數字孿生看板（可點工位、即時 popover/側欄、跑動輸送帶／狀態環） | ✓ 三欄大屏 + U 型產線 + 明細側欄 | ✓ 建築平面圖 + 明細卡 + 工位列表 | ✓ 蛇形脈動線 + 黏性明細卡 + 滾動聯動 |
| 4. 價格冊（12 樣本、分類／狀態 chips、卡片／列表） | ✓ | ✓ | ✓ |
| 5. 整機 BOM（4 專案、合計／已計價／待核實） | ✓ | ✓ | ✓ |
| 6. 5 分鐘參觀模式（9 站、聚光、滾動引導、字幕、上／下一站、暫停、結束） | ✓ HUD 字幕 | ✓ 明亮卡片 | ✓ 電影字幕 |
| 7. 1920×1080 無橫向滾動、1440×900 與手機可用 | ✓ | ✓ | ✓ |
| 繁體中文 + EN 雙語 | ✓ | ✓ | ✓ |
| 單文件離線（無 CDN／無網絡） | ✓ | ✓ | ✓ |

---

## 5. 本地預覽

### 方法一：直接開檔（最快）

三份 HTML 均為單文件、無外部依賴，直接用 Chrome／Safari 開啟即可：

```bash
open design/scheme-a-command-deck.html
open design/scheme-b-open-factory.html
open design/scheme-c-pulse-line.html
```

### 方法二：本地 HTTP 伺服器（建議，行為最接近正式站）

在倉庫根目錄執行：

```bash
python3 -m http.server 8080
```

然後瀏覽：

- `http://localhost:8080/design/scheme-a-command-deck.html`
- `http://localhost:8080/design/scheme-b-open-factory.html`
- `http://localhost:8080/design/scheme-c-pulse-line.html`

> 參觀模式、主題與語言會寫入 `localStorage`；如要重設回預設，清掉該站 localStorage 或用無痕視窗。

### 截圖重現（headless Chrome）

三份原型支援在 URL 加上 `?noanim=1`（等同無動效模式）：KPI 計數直接顯示最終數字、滾動揭示元素即時顯示、Canvas／SVG 動效靜止，適合 headless 截圖與低效能裝置。簡易重現指令：

```bash
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless=new --disable-gpu --hide-scrollbars --no-sandbox \
  --window-size=1920,1080 --virtual-time-budget=2500 \
  --screenshot=design/screenshots/scheme-a-1920x1080.png \
  "file://$PWD/design/scheme-a-command-deck.html?noanim=1"
```

把 `--window-size` 換成 `1440,900`、`file://...` 換成另外兩套即可重截。本輪交付的截圖同樣使用本機 Chrome headless（Node 22 + CDP，等動畫完成後擷取，不帶 `noanim`），因此保留預設動態首屏狀態。若直接以 CLI 截圖但不加 `?noanim=1`，`--virtual-time-budget` 會令 KPI 滾動計數停在半途，屬正常現象。

### 截圖清單

| 檔案 | 尺寸 | 內容 |
|---|---|---|
| `design/screenshots/scheme-a-1920x1080.png` | 1920×1080 | 方案 A 首屏（深色預設） |
| `design/screenshots/scheme-a-1440x900.png` | 1440×900 | 方案 A 首屏（深色） |
| `design/screenshots/scheme-a-mobile-390x844.png` | 390×844 | 方案 A 手機自檢 |
| `design/screenshots/scheme-b-1920x1080.png` | 1920×1080 | 方案 B 首屏（淺色預設） |
| `design/screenshots/scheme-b-1440x900.png` | 1440×900 | 方案 B 首屏（淺色） |
| `design/screenshots/scheme-b-mobile-390x844.png` | 390×844 | 方案 B 手機自檢 |
| `design/screenshots/scheme-c-1920x1080.png` | 1920×1080 | 方案 C 首屏（深色預設） |
| `design/screenshots/scheme-c-1440x900.png` | 1440×900 | 方案 C 首屏（深色） |
| `design/screenshots/scheme-c-mobile-390x844.png` | 390×844 | 方案 C 手機自檢 |

---

## 6. 自檢結果（Chrome headless + CDP）

以 Node 22 + Chrome DevTools Protocol 驅動真實 Chrome（`--headless=new`）逐套執行互動測試，共 **94 項檢查全部通過**（A 32、B 30、C 32），**console error 0、page exception 0**：

- **主題**：淺色／深色／跟隨系統三態切換、`localStorage` 記憶、`data-theme` 即時更新（含深色模式截圖目視檢查：方案 B 平面圖與插畫、方案 C 粒子取色均正常）。
- **語言**：`EN / 繁中` 切換；靜態文案 `data-i18n` 無漏 key；切換後動態零件卡、BOM、工位、導覽字幕同步更新；英文模式檢查僅餘品牌「智造港」、語言按鈕「繁中」與工位中文副標（刻意保留）。
- **五段流水線**：點擊任一階段，SVG 站點／按鈕／詳情同步；方案 C 滾動敘事觀察器在重繪語言後重新綁定（已修正並回歸測試）。
- **數位孿生**：工位列表、平面圖／脈動線節點、上／下一工位皆可切換；即時指標與 sparkline 更新；方案 B zone 聯動、方案 C 進度線 `stroke-dashoffset` 更新。
- **價格冊**：12 卡預設；分類／狀態雙重篩選及空狀態、重設、卡片／列表視圖切換（A 淘寶實核 8、B 傳感 2、C 開發板 6 等）。
- **BOM**：4 個專案切換；智能眼鏡顯示「待核實」；樹莓派 5 顯示 `¥680–860`；BOM 行數正確。
- **參觀模式**：每套 9 站、合計 300 秒（顯示 `/ 05:00`）；開始、計時遞進、暫停凍結、上／下一站、跳站圓點、語言切換即時翻譯字幕、結束、鍵盤 `Esc`；方案 B／C 聚光框跟隨目標。
- **響應式**：1920×1080、1440×900、390×844 三個視口 `scrollWidth <= innerWidth`（無橫向滾動）；手機寬度目視檢查通過。
- **離線**：三份 HTML 均無外部資源載入（無外部字體／CDN／圖片／API；原始碼中的 `http://www.w3.org/2000/svg` 僅為 SVG XML namespace 字串，不會發起網絡請求），斷網可直接開啟。

---

## 7. 未完成／風險／後續建議

- **原型性質**：三套皆為前端互動原型，零件、BOM、想法、實驗室為**內嵌真實取樣**（12 零件、4 整機、4 創意、8 實驗名稱），不是連結完整資料集；正式站需由 `data/*.json` 動態載入全量 1215 項與篩選搜尋。導航「價格冊／整機 BOM／創意庫／實驗室」在原型的錨點指向本頁預覽區塊，正式整合時應連到完整功能頁。
- **即時數據**：工位、產線、粒子與時鐘為示範模擬；接上真實資料時，只需替換 `updateLive()`／初始化數值，不動 UI 結構。
- **3D 展廳**：倉庫有 66 件文檔級 3D（`data/models.json`），本輪以 KPI 與文案呈現，未嵌入 `model-viewer` 或 3D 展廳互動，避免外部依賴與單文件體積膨脹。
- **品牌 Logo**：目前為簡約 SVG 字標（晶片 + 港灣波浪 + FabHarbor／智造港），正式品牌可替換同一位置的 SVG。
- **相容性**：只以本機 Chrome（macOS）headless 實測；Safari／Firefox 未實測。CSS 使用 `color-mix()`、`backdrop-filter`、`clip-path` 等現代特性（Chrome/Edge/Safari 新版本支援）。字體使用系統字（PingFang HK／Songti TC 等），不同平台字形略有差異，無外部字體載入。
- **無障礙**：已有 skip link、focus-visible 樣式、aria 屬性、鍵盤操作節點與按鈕；正式版建議再補色彩對比審計與 reduced-motion 全面回歸。
- **截圖**：已成功用本機 Chrome headless 產出 1920×1080、1440×900 與手機圖；如需其他方案狀態（例如深色模式 B、英文版、參觀模式中）可依第 5 節指令重截。
