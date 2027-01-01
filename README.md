> **獨立預設分支：`style/g3-tremor-telemetry`**  
> **方案名稱**：G3 · Tremor / Grafana 工業中控遙測大屏風  
> **開機預設配置**：`style: "g3"` · `layout: "l1"` · `role: "gov"`  
> **適用場景**：28px 工程藍圖網格＋四角瞄準角標＋SCADA 跑馬燈與大型 OEE 刻度儀表環，適合車間中控室遙測大屏

![G3 · Tremor / Grafana 工業中控遙測大屏風](design/screenshots/style-g3-tremor-telemetry.png)

---

# FabHarbor · 智造港

**由一粒元器件，到一座智慧工廠。** / *From a single component to a smart factory.*

**FabHarbor · 智造港**（香港自建智慧硬件平台）已升級為多角色、多風格、多佈局的正式全量智慧工廠工作台。當前正式主線（`main`）預設採用 **`G2 Magic Bento` 便當盒流光風格** ＋ **`L1 1080p 大屏指揮艙` 佈局骨架** ＋ **四大角色場景（對外參觀展示 `gov` ／ 供應鏈與採購 `supply` ／ 開發者與工程 `dev` ／ 後台營運管理 `admin`）**，同時完整保留並貫通 **1,215 項真實元器件價格冊**、淘寶／京東／Amazon 多渠道核價、**66 件有文檔依據真 3D 檢視器**、AI 硬體創意流水線（30 創意＋自訂拆解）、PCB 下單前 14 問檢查卡、動手實驗室（`lab.html` 20 實驗）與 ESP 工程課（`esp.html` 7 部 19 課）。

---

## 視覺方案與角色場景對比

### 4 大視覺風格對比（`G1–G4`）

![4 大視覺風格對比](design/screenshots/compare-4-styles.png)

### 3 種佈局骨架對比（`L1–L3`）

![3 種佈局骨架對比](design/screenshots/compare-3-layouts.png)

### 4 大角色場景對比（`R1–R4`）

![4 大角色場景對比](design/screenshots/compare-4-roles.png)

---

## 獨立分支索引與預設配置

正式站透過 `assets/cockpit/cockpit-config.js` 的 `window.FABHARBOR_DEFAULT_CONFIG` 控制預設視覺與佈局，各獨立預覽分支僅需覆寫預設配置即可開箱即用，同時支援 URL 參數即時熱切換：

| 分支名稱 | 類型 | 預設配置 | 視覺與結構特徵 |
|---|---|---|---|
| `main` | 正式主線 | `g2` + `l1` + `gov` | Magic Bento 流光便當盒 ＋ 1080p 大屏指揮艙 ＋ 四大角色閉環 |
| `style/g1-geist-linear` | 視覺風格 | `style: 'g1'` | Geist / Linear 極簡精密線框：44px 貼邊命令頂欄、`0px` 銳利邊角、`1px` Hairline 網格與 `+` 十字角標 |
| `style/g2-magic-bento` | 視覺風格（主線預設） | `style: 'g2'` | Magic Bento 便當盒流光：膠囊頂欄、不對稱焦點 Hero（動態 Border Beam）、Spotlight 懸浮光斑、`18–22px` 圓角 |
| `style/g3-tremor-telemetry` | 視覺風格 | `style: 'g3'` | Tremor / Grafana 工業中控遙測：`28px` 藍圖網格、四角瞄準括號、`3.5px` 狀態色條、SCADA 時鐘與跑馬燈 |
| `style/g4-glass-spatial` | 視覺風格 | `style: 'g4'` | Glass Spatial 毛玻璃空間展廳：柔和多色環境光場、`backdrop-filter: blur(26px)` 卡片與舒展展廳留白 |
| `layout/l1-kiosk-command-deck` | 佈局骨架（主線預設） | `layout: 'l1'` | 1080p 大屏指揮艙：政府參觀牆幕緊湊駕駛艙，首屏多欄並排直連全量業務 |
| `layout/l2-sidebar-workbench` | 佈局骨架 | `layout: 'l2'` | 現代側欄工作台：固定 `248px` 左側導航欄 ＋ 中央工作區 ＋ 右側檢視摘要 |
| `layout/l3-editorial-showcase` | 佈局骨架 | `layout: 'l3'` | 便當盒敘事展廳：左黏性章節進度軌 ＋ 雙欄海報式 Hero ＋ 縱向敘事章節 |

---

## URL 參數即時熱切換

無需重新建置，直接在 `index.html` 後附加查詢參數即可組合任意風格、佈局、角色、主題與語言：

```text
index.html?style=g2&layout=l1&role=gov&theme=dark&lang=zh-HK
```

| 參數 | 可選值 | 預設值 | 說明 |
|---|---|---|---|
| `role` | `gov` \| `supply` \| `dev` \| `admin` | `gov` | 四大角色場景：`gov` 對外參觀展示（含 5 分鐘 9 站導覽島＋Kiosk）、`supply` 供應鏈與採購（BOM 1/100/1,000 階梯試算＋CSV 匯出）、`dev` 開發者與工程（66 件 3D 牆＋創意流水線＋PCB 14 問）、`admin` 後台營運管理（示範遙測＋1,215 主數據稽核＋風格發布台） |
| `style` | `g1` \| `g2` \| `g3` \| `g4` | `g2` | 四大結構級視覺流派 |
| `layout` | `l1` \| `l2` \| `l3` | `l1` | 三種頁面佈局骨架 |
| `theme` | `light` \| `dark` \| `system` | `system` | 淺色／深色／跟隨系統三態切換（嚴守原站色板變數） |
| `lang` | `zh-HK` \| `en` | `zh-HK` | 香港繁體中文／英文雙語介面 |

> **全局快捷鍵**：隨時按 `⌘K`（macOS）或 `Ctrl+K`（Windows/Linux）呼出全局命令面板，以繁簡互通正規化即時搜尋全部 1,215 項真實元器件、整機 BOM、30 個硬體創意、6 個工位與系統切換指令。

---

## 核心真實能力與資料底座

| 模組 | 內容與真實口徑 | 資料／入口 |
|---|---|---|
| 元器件價格冊 | 1,215 項真實零件（1,195 已計價、20 待核實不編價）、淘寶／京東／Amazon 多渠道核價對比與繁簡互通搜尋 | `data/parts.json` |
| 整機 BOM 與階梯試算 | 25 個整機 AI 硬件項目示例；供應鏈角色支援 1 套打樣／100 套試產／1,000 套量產階梯試算與一鍵匯出 `.csv` 報價單 | `data/projects.json` |
| 3D 互動檢視器 | 66 件有開源／官方文檔依據之真 3D（GLB）檢視器，以及 Pi 5 / Pico 2 高精度互動板卡專頁 | `data/models.json`、`assets/kaataa-pi5/`、`assets/kaataa-pico2/` |
| AI 硬件創意流水線 | 30 個點子全量、63 個外部開源 DIY 項目、本地規則或 BYOK 需求拆解、火花碰撞器與買前仿真閘門 | `data/ideas.json`、`data/sim-validation.json` |
| PCB 下單前檢查卡 | 14 問工程防呆檢查卡，一鍵複製提問清單 | `scripts/pcb_snippet.html` |
| 動手實驗室 | 20 個 Three.js 互動電子小實驗（獨立頁面） | `lab.html` |
| ESP 工程課 | ESP32 工程教程七篇 19 課、八層收斂排障與每課七欄目（獨立頁面） | `esp.html` |
| 正式站 Cockpit 模組 | 預設配置、四大風格與三種佈局樣式、四大角色場景與全局 `⌘K` 引擎（由 `scripts/build.py` 單一來源穩定注入） | `assets/cockpit/` |

---

## 本機預覽與單一來源建置

```bash
python3 scripts/build.py          # 驗證資料並由單一來源重新生成 index.html、lab.html 與 data/parts.csv
python3 -m http.server 8000       # 瀏覽 http://localhost:8000/index.html（另有 lab.html、esp.html）
```

---

## 目錄結構

```text
index.html              正式全量主頁（由 scripts/build.py 建置，內嵌全部真實資料）
lab.html                動手實驗室（20 個互動 3D 實驗）
esp.html                ESP32 工程教程（七篇 19 課）
assets/cockpit/         正式站 Cockpit 模組（cockpit-config.js / cockpit.css / cockpit.js）
assets/brand/           品牌原創 SVG（logo / logo-dark / favicon / hero）
assets/kaataa-pi5/      Raspberry Pi 5 高精度互動 3D 板卡專頁
assets/kaataa-pico2/    Raspberry Pi Pico 2 高精度互動 3D 板卡專頁
assets/                 零件實拍圖、GLB 3D 模型與離線資源
data/                   parts.json / projects.json / ideas.json / models.json 等真實資料
scripts/                build.py 建置腳本與功能片段
design/                 設計研究稿與對比海報截圖
CREDITS.md              第三方圖片／3D 素材來源說明
LICENSE                 原始 MIT 授權
```

---

## 開源出處與許可證

本專案程式碼基於 **MIT 授權**的開源項目 `open-hardware-bom`（Copyright (c) 2026 momoq）獨立改造，已重新命名為 **FabHarbor · 智造港**，並移除原站品牌與第三方推廣連結。原始 [LICENSE](LICENSE) 版權聲明原樣保留；`assets/` 下第三方產品圖與參考素材來源詳見 [CREDITS.md](CREDITS.md)（僅作零件識別示意，不在 MIT 許可範圍內，權利人可要求移除）。

---

## English Summary

**FabHarbor** is a Hong Kong smart-hardware platform combining a 1,215-part real price book (Taobao / JD / Amazon multi-channel verification, 20 unverified items transparently flagged), 66 documented 3D GLB models plus dedicated Pi 5 & Pico 2 interactive board pages, a 30-idea AI hardware pipeline with simulation gating, a 14-question PCB pre-order checklist, a 20-experiment 3D hands-on lab (`lab.html`), and a 7-part / 19-lesson ESP32 engineering course (`esp.html`). The official production line defaults to **`G2 Magic Bento` + `L1 1080p Command Deck`** across **4 role workspaces** (`?role=gov|supply|dev|admin`), with live URL-driven switching across styles `G1–G4`, layouts `L1–L3`, light/dark/system themes, and zh-HK/EN bilingual UI. Independently rebranded and extended from the MIT-licensed `open-hardware-bom` (Copyright (c) 2026 momoq); see [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md).
