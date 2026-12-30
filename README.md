# FabHarbor · 智造港

**由一粒元器件，到一座智慧工廠。** / *From a single component to a smart factory.*

FabHarbor · 智造港（香港自建項目）是一個智慧硬件工作台：先查零件價格、拆解創意、算清 BOM，再跑仿真驗證，通過才進入採購、組裝與成品驗收。介面為香港繁體中文，沿用原站淺色／深色／跟隨系統主題與既有色板。

## 開源出處與獨立改造聲明

本專案程式碼基於 **MIT 授權**的開源項目 `open-hardware-bom`（Copyright (c) 2026 momoq）獨立改造，已重新命名為 **FabHarbor · 智造港**，並移除原站品牌、網址、部署按鈕與第三方推廣署名；資料結構、價格資料與主要功能沿用原項目。原始 `LICENSE` 版權聲明原樣保留。

- `LICENSE`：MIT 授權（保留原版權聲明，必須保留）。
- `CREDITS.md`：第三方產品圖、3D 素材與參考來源說明（保留）。
- 除 `LICENSE` 明示的程式碼授權外，`assets/` 下的第三方產品圖僅作零件識別示意，不在 MIT 許可範圍內，來源見 `CREDITS.md`，權利人可要求移除。

### 階段 0 改造範圍

- 品牌視覺：`assets/brand/logo.svg`、`logo-dark.svg`、`favicon.svg`、`hero.svg`（原創 SVG，接入 `index.html`、`lab.html` 與 `esp.html`）。
- 用戶可見文案改為香港繁體中文；`data/` 內 1200+ 零件名稱與描述資料本階段保持原文（下階段再處理）。
- 移除原站品牌、網址、開源倉庫／網站版連結、一鍵部署入口與相關設定檔。
- 移除 3D 頁面的第三方推廣署名與原站連結，保留 3D 展示技術內容；第三方素材出處保留於 `CREDITS.md`。
- 同步上游 `open-hardware-bom`（至 `1f9fce0`）的 `esp.html`：整合 ESP32 工程教程（七篇 19 課），完成 FabHarbor 品牌化、香港繁體中文化、三態主題切換，並在 `index.html`、`lab.html` 加入「ESP 工程課」導航入口。

## 主要功能

| 層 | 內容 | 資料檔 |
|---|---|---|
| 零件價格冊 | 1215 項零件，含規格、參考價／實核價、來源與核價日期；核心 100 項另有 Amazon 美元價參考；20 項待核實不編價 | `data/parts.json` |
| 整機 BOM 示例 | 25 個 AI 硬件項目示例，合計只計已計價非可選件 | `data/projects.json` `examples` |
| 外部 DIY 項目索引 | 63 個已核實開源項目，含許可證、難度、預算與所用零件 | `data/projects.json` `externalProjects` |
| 創意庫與火花碰撞器 | 30 個點子全量（平台／AI 能力／場景、五段進度）與組合草稿 | `data/ideas.json` |
| 需求拆解 | 本地規則拆解（不調用模型）；可自備 API Key（BYOK）直連所選廠商，Key 只存本機瀏覽器 | `data/decompose-rules.json` |
| 五段流程與買前驗證 | 創意 → 仿真 → 採購 → 組裝 → 成品；未仿真通過不進採購清單 | `data/sim-validation.json` |
| PCB 下單前檢查卡 | 14 問提問卡，可複製給畫板 Agent | `scripts/pcb_snippet.html` |
| 動手實驗室 | 20 個電子小實驗（獨立頁 `lab.html`），Three.js 真 3D | `scripts/plab_snippet.html` |
| ESP 工程課 | ESP32 工程教程七篇 19 課（不含語音篇 16 課，含可選語音篇 19 課）：同一塊 ESP32-S3-DevKitC-1 由認板供電長成桌面環境小站，八層收斂排障、每課七欄目（獨立頁 `esp.html`） | `esp.html` |
| 3D 展示 | 66 件文檔依據 3D（GLB）與 3D 互動展示頁 | `data/models.json`、`assets/models/`、`assets/kaataa-*` |

## 主題與視覺

- 沿用既有 CSS 變數色板（主色 `#0b7a6e`，深色主色 `#2dd4bf`），不引入新配色。
- 支援淺色／深色／跟隨系統切換，偏好儲存於 `localStorage`（`ohb-theme`）。
- 品牌主視覺與圖標位於 `assets/brand/`，深色模式自動切換 `logo-dark.svg`。

## 本機預覽與重新生成

```bash
python3 scripts/build.py          # 由 data/*.json 重新生成 index.html、lab.html 與 data/parts.csv
python3 -m http.server 8000       # 預覽 http://localhost:8000/index.html（另有 lab.html、esp.html）
```

`index.html` 已內嵌資料，可直接以靜態伺服器或本機檔案開啟；本階段未包含任何部署設定。

## 目錄結構

```
index.html              主頁（BOM 價格冊 / 創意流水線 / PCB 檢查卡）
lab.html                動手實驗室
esp.html                ESP32 工程教程（七篇 19 課）
assets/brand/           品牌 SVG（logo / logo-dark / favicon / hero）
assets/                 零件圖、模型、3D 展示頁
data/                   零件、專案、創意、仿真等 JSON 資料
scripts/                生成腳本與頁面片段
skills/                 需求拆解方法說明
CREDITS.md              第三方圖片／素材來源
LICENSE                 原始 MIT 授權
```

## 貢獻與資料口徑

- 價格必須有來源連結、核價日期與明確規格；查不到可信價格一律標「待核實」，禁止編價。
- 修改資料後執行 `python3 scripts/build.py`，會驗證 slug、價格區間、來源連結、圖片與零件引用。
- 詳見 `CONTRIBUTING.md`。

## English summary

FabHarbor is a Hong Kong smart-hardware workbench covering a 1215-part price book, full-build BOM examples, external project index, idea pipeline with local rule-based decomposition (optional BYOK), PCB pre-order checklist, a standalone hands-on lab, and the ESP32 Engineering Course (`esp.html`, 7 parts / 19 lessons). The UI is in Traditional Chinese (Hong Kong) for Phase 0; 1200+ part names and descriptions in `data/` remain in Simplified Chinese until Phase 2. This project is independently rebranded and modified from the MIT-licensed `open-hardware-bom` (Copyright (c) 2026 momoq); the original `LICENSE` is preserved and third-party asset credits remain in `CREDITS.md`.

## 許可證

程式碼與資料整理採用 [MIT](LICENSE)。圖片除外，見 [CREDITS.md](CREDITS.md)。
