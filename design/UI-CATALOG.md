# FabHarbor · 智造港 — 點菜式 UI 設計菜單 (`UI-CATALOG.md`)

> **品牌口號**：由一粒元器件，到一座智慧工廠 · *From a single component to a smart factory*  
> **互動工作台入口**：[`design/ui-studio.html`](./ui-studio.html)（單文件、無外網 CDN、同時支援 `python3 -m http.server` 與 `file://` 直接開啟）

本菜單提供給董事長、設計團隊與工程師作為**視覺化「點菜」索引**：所有設計流派（`G1–G4`）、頁面骨架（`L1–L3`）、主流組件積木（`C1–C8`）與表面質感令牌皆可在 `ui-studio.html` 內即時切換預覽，並透過右上角「UI 自選台」（快捷鍵 `Shift+D`）一鍵複製 1 行 UI 配方，或以 URL 參數直達指定組合。

---

## 1. 四大 GitHub 高星設計流派 (`G1–G4`)

全部流派皆嚴格沿用原站 `index.html` 的品牌色板變數（`--bg`、`--surface`、`--surface2`、`--ink`、`--muted`、`--line`、`--accent`、`--amber`、`--red`、`--blue`），支援**淺色 / 深色 / 跟隨系統**三態切換。

| 代號 | 流派名稱 | GitHub 高評價參考來源 | 視覺語言與適用場景 | URL 快速直達 |
|---|---|---|---|---|
| **G1** | **Geist / Linear Precision** | `shadcn/ui` · Vercel Geist · Linear App | 1px 精緻 hairline 線框、微弱內高光、清晰黑白灰資訊層級＋品牌青綠信號點、鍵盤快捷鍵徽章 (`⌘K` / `⇧D`)。適合日常工作台、產品工程介面與政府高規格匯報。 | [`?preset=g1&layout=l1&theme=dark`](./ui-studio.html?preset=g1&layout=l1&theme=dark) / [`淺色版`](./ui-studio.html?preset=g1&layout=l1&theme=light) |
| **G2** | **Magic Bento Showcase** | `magicuidesign/magicui` · Aceternity UI | 不對稱多跨度 Bento 便當盒網格、滑鼠追蹤徑向 **Spotlight** 聚光卡、主焦點面板動態 **Border Beam** 流光邊框。適合展廳大屏與高辨識度首頁。 | [`?preset=g2&layout=l1&theme=dark`](./ui-studio.html?preset=g2&layout=l1&theme=dark) |
| **G3** | **Tremor Industrial Telemetry** | `tremorlabs/tremor` · Grafana Scenes | 高密度控制室遙測看板、`6px` 銳利圓角、工程格 Blueprint 底紋、面板編號碼（`DAG-02` / `TEL-03` / `CAD-05`）、30 格狀態塊條與十字準星波形。適合智慧工廠中控牆幕。 | [`?preset=g3&layout=l1&theme=dark`](./ui-studio.html?preset=g3&layout=l1&theme=dark) |
| **G4** | **Glass Spatial Studio** | Spatial Glassmorphism · Apple Vision / Exhibition UI | 分層毛玻璃 `backdrop-filter` 景深、柔和環境品牌色光暈、`18px` 溫潤圓角與舒展展廳留白。適合白底簡報、政府貴賓展廳與品牌故事呈現。 | [`?preset=g4&layout=l3&theme=light`](./ui-studio.html?preset=g4&layout=l3&theme=light) |

---

## 2. 三種頁面骨架 (`L1–L3`)

| 代號 | 骨架名稱 | 結構說明 | 建議搭配場合 | URL 直達 |
|---|---|---|---|---|
| **L1** | **1080p 大屏指揮艙 (Kiosk Command Deck)** | 專為 `1920×1080` 考察牆幕優化：頂欄指揮條 → 7 項校準 KPI 橫帶 → 首屏三欄並排（產線 DAG + 遙測看板 + 3D 展台），下方承接價格冊與 BOM 工作台。 | 政府參觀牆幕大屏、全屏 Kiosk 演示 | [`?layout=l1&preset=g1&theme=dark`](./ui-studio.html?layout=l1&preset=g1&theme=dark) |
| **L2** | **現代側欄工作台 (Linear / shadcn App Shell)** | 可摺疊左側導航欄（244px ↔ 66px 圖標軌）＋主工作區流式畫布＋右側滑出 Sheet 檢視器。 | 工程師與採購日常選型、BOM 審計 | [`?layout=l2&preset=g1&theme=dark`](./ui-studio.html?layout=l2&preset=g1&theme=dark) |
| **L3** | **敘事便當盒展廳 (Bento Showcase)** | 雜誌級首屏宣言橫幅＋12 欄不對稱 Bento 模組展陳＋互動數字孿生與全寬核價目錄。 | 官網首頁、媒體簡報、沉浸式展廳 | [`?layout=l3&preset=g4&theme=light`](./ui-studio.html?layout=l3&preset=g4&theme=light) |

---

## 3. 八個可獨立開關的主流交互組件積木 (`C1–C8`)

所有組件均可在「UI 自選台」內即時逐個啟用或關閉，並同步反映至 URL `?modules=c1,c2,...` 參數。

| 代號 | 組件名稱 | 參考靈感 | 實作功能與真實資料來源 |
|---|---|---|---|
| **C1** | **⌘K 全局命令面板** | `pacocoursey/cmdk` · Linear | `⌘K` / `Ctrl+K` 開關；模糊搜尋 27 件取自 `data/parts.json` 的真實零件、6 個取自 `data/projects.json` 的整機 BOM、6 個智慧工廠工位、ESP 7 部 19 課課程，以及即時切換 `G1–G4` / `L1–L3` / 主題 / 雙語 / 導覽；完整鍵盤 `↑↓↵` 與 `Esc`。 |
| **C2** | **節點連線產線畫布** | `xyflow/xyflow` (React Flow) | 五段流水線（創意拆解 → 仿真驗證 → 全球核價 → SMT/DIP 智造 → 質檢交付）聯動 6 個車間機台節點（SMT 貼片線、AOI 光學檢測、DIP 波峰焊、整機總裝、72h 老化艙、AGV 智慧立庫）；支援滑鼠**自由拖曳節點**並即時重算 Bezier 流動封包路徑、縮放／適配／重置／暫停，點擊節點直開右側遙測抽屜。 |
| **C3** | **狀態塊條與微波形** | `tremorlabs/tremor` | 30 格可懸停 **Status Tracker** 班次開機／良率條（懸停即時讀數）、帶滑鼠**十字準星**的漸變 Area Sparkline（可切 UPH / 良率 / OEE）、3 個 SVG 環形儀表（OEE 92.4% / 良率 99.3% / 稼動率 95.8%，明示為示範遙測），並搭配倉庫實測 7 大 KPI。 |
| **C4** | **右側滑出詳情抽屜** | Radix UI / `shadcn/ui` Sheet | 點擊任意零件、整機 BOM、產線工位或 ESP 課程單元從右側平滑滑出；含 4 個分段 Tab：`規格文檔`、`淘寶·京東·Amazon 多家核價對比`（按匯率 7.15 對標、待核實絕不編價）、`3D 結構預覽`、`關聯整機與實驗`。 |
| **C5** | **互動 3D 元器件與開發板展台** | Hardware Spec 3D / `<model-viewer>` | 內建離線／`file://` 完美運行的 **5 層透視 3D PCB 互動展台**（滑鼠拖曳旋轉、`ESP32-S3 SoC` / `GPIO` / `USB-C` / `RF 天線` 四大可點熱點、0–100% **PCB 分層爆炸檢視**滑桿與自動旋轉）；透過 `python3 -m http.server` 瀏覽時更可一鍵切換載入本地 `../assets/model-viewer.min.js` 與真實 `../assets/models/*.glb`（`esp32-s3.glb`、`xiaozhi-assembly.glb`、`raspberry-pi-5.glb`、`m5stack-cores3.glb`、`xiao-esp32s3-sense.glb`）。 |
| **C6** | **聚光燈懸浮與流光邊框** | Magic UI / Aceternity | 滑鼠追蹤徑向 Spotlight 卡片光暈與主焦點區動態 Border Beam 流光邊框；關閉 C6 即還原為靜態 1px 邊框方便對比。 |
| **C7** | **底部懸浮參觀導覽島 + Kiosk 全屏** | Apple Dynamic Island HUD | 專為香港政府考察設計的 **5 分鐘（300 秒）9 站自動導覽**毛玻璃懸浮島：播放／暫停、上／下一站、9 站快速跳轉膠囊、中英雙語旁白字幕、目標區塊聚光環與一鍵 Kiosk 全屏模式。 |
| **C8** | **全雙語 (HK 繁中 / EN) + 篩選 + Sonner Toast** | `emilkowalski/sonner` | 地道香港繁體中文與英文完整雙語切換、零件價格冊多維篩選（分類膠囊、核價狀態、搜尋、卡片／表格切換）、6 款真實整機 BOM 成本分解條，以及右下角堆疊式 Sonner Toast 即時反饋。 |

---

## 4. URL 查詢參數雙向同步參考

在 `design/ui-studio.html` 切換任何選項都會即時寫入 URL 查詢參數，可直接貼給團隊或嵌入簡報連結：

| 參數 | 可選值 | 預設值 |
|---|---|---|
| `preset` | `g1` \| `g2` \| `g3` \| `g4` | `g1` |
| `layout` | `l1` \| `l2` \| `l3` | `l1` |
| `theme` | `light` \| `dark` \| `system` | `dark` |
| `lang` | `zh-HK` \| `en` | `zh-HK` |
| `pattern` | `dots` \| `blueprint` \| `clean` | 依流派自動預設 |
| `material` | `solid` \| `glass` | 依流派自動預設 |
| `radius` | `6` \| `12` \| `18` | 依流派自動預設 |
| `density` | `compact` \| `standard` \| `spacious` | 依流派自動預設 |
| `modules` | `c1,c2,c3,c4,c5,c6,c7,c8` 子集 | 全開 |
| `picker` / `sheet` | `1`（載入時預先展開自選台或詳情抽屜） | 關閉 |
| `noanim` | `1`（靜止動畫模式，供截圖與無障礙測試） | 關閉 |

### 精選一鍵直達組合

- **政府大屏深色精密指揮艙（預設）**：`design/ui-studio.html?preset=g1&layout=l1&theme=dark`
- **白底簡報精密版**：`design/ui-studio.html?preset=g1&layout=l1&theme=light`
- **Magic Bento 科技展廳大屏**：`design/ui-studio.html?preset=g2&layout=l1&theme=dark`
- **Tremor 控制室高密度遙測牆**：`design/ui-studio.html?preset=g3&layout=l1&theme=dark`
- **毛玻璃空間展廳（淺色敘事版）**：`design/ui-studio.html?preset=g4&layout=l3&theme=light`
- **工程師側欄工作台（Linear App Shell）**：`design/ui-studio.html?preset=g1&layout=l2&theme=dark`
- **展開自選台＋詳情抽屜預覽**：`design/ui-studio.html?preset=g2&layout=l1&theme=dark&picker=1&sheet=1`
