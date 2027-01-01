# FabHarbor · 智造港 — UI Studio v3 視覺點菜目錄 (`UI-CATALOG.md`)

> **品牌口號**：由一粒元器件，到一座智慧工廠 · *From a single component to a smart factory*  
> **分支**：`design/ui-studio-v3`  
> **單檔互動工作台**：[`design/ui-studio.html`](./ui-studio.html)（單文件、無外網 CDN、同時支援 `python3 -m http.server` 與 `file://` 直接開啟）

本目錄以 **同框標註對比海報 + `1920×1080` 全屏原圖 + 場景選型表 + 獨立分支深化指引**，協助董事長、設計團隊與工程師一眼選出最適合的風格（`G1–G4`）、骨架（`L1–L3`）與角色場景（`R1–R4`）。所有組合均嚴格沿用原站 `index.html` CSS 色板變數，並支援 **淺色 / 深色 / 跟隨系統** 三態與 **香港繁體中文 / English** 雙語即時切換。

---

## 一、三大同框標註對比海報（一眼決策）

### 1. 四大設計流派結構級對比（控制變數：`L1 大屏指揮艙 · R1 參觀展示`）

![FabHarbor UI Studio v3 四大設計流派對比海報](screenshots/compare-4-styles.png)

### 2. 三種應用骨架結構級對比（控制變數：`G2 Magic Bento · R1 參觀展示`）

![FabHarbor UI Studio v3 三種應用骨架對比海報](screenshots/compare-3-layouts.png)

### 3. 四大業務角色場景對比（`?role=gov | supply | dev | admin`）

![FabHarbor UI Studio v3 四大角色場景對比海報](screenshots/compare-4-roles.png)

---

## 二、使用場景分類與推薦配方表

| 使用場景 | 推薦風格 | 推薦骨架 | 推薦角色 | 預設主題 | URL 快速直達 |
|---|---|---|---|---|---|
| **政府考察大屏 / 展廳電視牆（預設）** | `G2 Magic Bento` | `L1 大屏指揮艙` | `R1 對外展示 (gov)` | 深色（亦可一鍵淺色） | [`?preset=g2&layout=l1&role=gov&theme=dark`](./ui-studio.html?preset=g2&layout=l1&role=gov&theme=dark) |
| **工程師規格審查 / 精密技術簡報** | `G1 Geist / Linear` | `L1` 或 `L2` | `R3 開發工程 (dev)` | 深色 / 淺色 | [`?preset=g1&layout=l1&role=gov&theme=dark`](./ui-studio.html?preset=g1&layout=l1&role=gov&theme=dark) |
| **智慧工廠車間中控室 SCADA 監控牆** | `G3 Tremor SCADA` | `L1 大屏指揮艙` | `R4 後台管理 (admin)` | 深色 | [`?preset=g3&layout=l1&role=admin&theme=dark`](./ui-studio.html?preset=g3&layout=l1&role=admin&theme=dark) |
| **白底貴賓簡報 / 創科展覽畫廊投影** | `G4 Glass Spatial` | `L3 敘事展廳頁` | `R1 對外展示 (gov)` | 淺色 | [`?preset=g4&layout=l3&role=gov&theme=light`](./ui-studio.html?preset=g4&layout=l3&role=gov&theme=light) |
| **供應鏈採購核價與批量 BOM 試算** | `G2` 或 `G1` | `L2 三欄工作台` | `R2 供應鏈 (supply)` | 深色 / 淺色 | [`?preset=g2&layout=l2&role=supply&theme=dark`](./ui-studio.html?preset=g2&layout=l2&role=supply&theme=dark) |
| **硬體研發拆解與 PCB 下單前 14 問盲審** | `G1` 或 `G2` | `L2 三欄工作台` | `R3 開發工程 (dev)` | 深色 | [`?preset=g1&layout=l2&role=dev&theme=dark`](./ui-studio.html?preset=g1&layout=l2&role=dev&theme=dark) |
| **領導匯報 / 對外發布敘事簡報頁** | `G2` 或 `G4` | `L3 敘事展廳頁` | `R1 對外展示 (gov)` | 深色 / 淺色 | [`?preset=g2&layout=l3&role=gov&theme=dark`](./ui-studio.html?preset=g2&layout=l3&role=gov&theme=dark) |

---

## 三、四大設計流派單張高清大圖 (`1920×1080`)

### `G2 · Magic Bento 便當盒流光風`（預設 #1 · 分支 `style/g2-magic-bento`）

- **結構視覺特徵**：懸浮分離式 `999px` 膠囊頂欄（毛玻璃＋1px 高光邊）；不對稱多跨度 Hero Bento 便當盒馬賽克——左側 2 行焦點主卡帶 `2.5px` 動態 conic **Border Beam** 流光框＋徑向翡翠內光暈＋卡內 3 個焦點指標；右上抬升 3D PCB 展台卡；右下 3 塊彩色 Squircle 小卡與滑鼠追蹤 Spotlight 光斑。
- **直達**：[`深色版`](./ui-studio.html?preset=g2&layout=l1&role=gov&theme=dark) ｜ [`淺色版`](./ui-studio.html?preset=g2&layout=l1&role=gov&theme=light)

![G2 Magic Bento 深色大圖](screenshots/style-g2-magic-bento.png)

![G2 Magic Bento 淺色主題驗證](screenshots/style-g2-magic-bento-light.png)

---

### `G1 · Geist / Linear 極簡精密線框風`（分支 `style/g1-geist-linear`）

- **結構視覺特徵**：貼邊全寬 `44px` 極細命令頂欄（`border-radius: 0`、等寬路徑 `fabharbor / hk-smart-factory / main`、`⌘K` 與 `1–4` 鍵帽）；真正零間距 1px Hairline 建築格紙（`gap: 0`，全頁 `0px` 圓角），每個網格交點顯示單一銳利 `+` 十字準星；極致無彩色平面僅以品牌青綠作 `6px` 狀態點、`1.5px` 折線與 `2px` 活動底線；KPI 採 `01 // METRIC` 報表排版與細字重等寬大數。
- **直達**：[`G1 深色`](./ui-studio.html?preset=g1&layout=l1&role=gov&theme=dark) ｜ [`G1 淺色`](./ui-studio.html?preset=g1&layout=l1&role=gov&theme=light)

![G1 Geist / Linear 大圖](screenshots/style-g1-geist-linear.png)

---

### `G3 · Tremor / Grafana 工業中控遙測大屏風`（分支 `style/g3-tremor-telemetry`）

- **結構視覺特徵**：戰術 SCADA 分段頂欄（即時綠／琥珀遙測跑馬燈＋數位 `HKT` 班次時鐘盒與 `ALM:01` 告警計數）；清晰 `28px` 工程藍圖座標網格＋每面板四角 `⌜ ⌝ / ⌞ ⌟` 瞄準角標＋`4px` 銳利圓角＋`3.5px` 狀態色條進度 KPI；圖表主導中控艙——頂部全寬多序列遙測波形、30 班次熱力狀態塊與 3 個帶外環刻度盤的大型徑向 OEE／直通良率／稼動率儀表環，並附工業銘牌（`[MOD-01 // SCADA]`、`[MOD-02 // DAG]`、`[MOD-03 // CAD-3D]`）。
- **直達**：[`G3 深色`](./ui-studio.html?preset=g3&layout=l1&role=gov&theme=dark)

![G3 Tremor / Grafana SCADA 大圖](screenshots/style-g3-tremor-telemetry.png)

---

### `G4 · Glass Spatial 毛玻璃空間展廳風`（分支 `style/g4-glass-spatial`）

- **結構視覺特徵**：界面後方鋪設多色環境光球畫布（柔和海沫綠、海港青、暖琥珀），讓 `backdrop-filter: blur(28px) saturate(185%)` 半透明毛玻璃面板＋頂邊鏡面高光明顯折射背景景深；置中展覽海報式頂欄與置中膠囊 KPI，`24px` 空間大圓角與 `26px` 舒展畫廊留白。
- **直達**：[`G4 淺色`](./ui-studio.html?preset=g4&layout=l1&role=gov&theme=light) ｜ [`G4 深色`](./ui-studio.html?preset=g4&layout=l1&role=gov&theme=dark)

![G4 Glass Spatial 大圖](screenshots/style-g4-glass-spatial.png)

---

## 四、三種頁面骨架單張高清大圖 (`1920×1080`)

### `L1 · 1080p 大屏指揮艙`（分支 `layout/l1-kiosk-command-deck`）
![L1 1080p 大屏指揮艙](screenshots/layout-l1-kiosk-deck.png)

### `L2 · 現代側欄三欄工作台`（分支 `layout/l2-sidebar-workbench`）
固定 `248px` 左側導航樹＋中央高密度產線／遙測／多渠道核價表主作業區＋右側常駐展開 `360px` Live Inspector（含選中元器件規格、淘寶／京東／Amazon 報價條與等軸測迷你 3D 預覽）。
![L2 現代側欄三欄工作台](screenshots/layout-l2-sidebar-workbench.png)

### `L3 · 便當盒敘事展廳頁`（分支 `layout/l3-editorial-showcase`）
左側黏性章節進度軌（`01 總覽與 3D → 02 智造產線 DAG → 03 車間遙測良率 → 04 全球透明核價 → 05 整機與 ESP 課`）＋全寬雙欄海報式 Hero 舞台（左巨幅主標與 4 項焦點數據＋右大型互動 3D PCB 爆炸圖）。
![L3 便當盒敘事展廳頁](screenshots/layout-l3-editorial-showcase.png)

---

## 五、四大業務角色工作區單張高清大圖 (`1920×1080`)

### `R1 · 對外參觀展示` (`?role=gov`)
![R1 對外參觀展示](screenshots/role-r1-gov-showcase.png)

### `R2 · 供應鏈與採購` (`?role=supply`)
BOM `1 / 100 / 1,000` 套階梯試算器、品類成本佔比條、一鍵匯出 CSV 報價單、淘寶·京東·Amazon 多渠道實核價差矩陣（置頂呈現 7 項三端含京東實核元器件）與全倉 20 項待核實缺口追蹤清單。
![R2 供應鏈與採購](screenshots/role-r2-supply-chain.png)

### `R3 · 開發者與工程` (`?role=dev`)
互動 AI 硬體創意拆解器（本地規則引擎、嚴守不編價）、3D 引腳熱點與 5 層 PCB 爆炸圖、PCB 下單前 14 問檢查卡（`5 / 10 / 14` 階梯＋一鍵複製給 Agent 盲審）與 20 個動手實驗＋ESP 七篇 19 課快捷矩陣。
![R3 開發者與工程](screenshots/role-r3-developer-rd.png)

### `R4 · 後台營運管理` (`?role=admin`)
6 工位即時 OEE / UPH / 溫度監控矩陣與工單告警日誌（`ALL / WARN / OK` 篩選）、1,215 項主數據品質與核價覆蓋稽核面板、大屏預設風格／骨架／主題與 URL 發布控制台。
![R4 後台營運管理](screenshots/role-r4-ops-admin.png)

---

## 六、八個可獨立開關組件 (`C1–C8`) 與 URL 雙向同步

| 代號 | 組件名稱 | 關鍵互動能力 |
|---|---|---|
| **C1** | `⌘K` 全局命令面板 | 模糊檢索 27 件真實零件、6 套整機 BOM，及即時切換 `G1–G4` / `L1–L3` / `R1–R4`（支援鍵盤 `↑↓↵` / `Esc` 與數字鍵 `1–4` 快切風格）。 |
| **C2** | 節點連線產線畫布 (DAG) | 5 段智造流水線聯動 6 個可自由拖曳車間工位節點，即時重算 Bezier 流動封包路徑，點擊直開右側遙測抽屜。 |
| **C3** | 狀態塊條與控制室遙測 | 30 班次可懸停 Status Tracker、多序列十字準星 Area Sparkline（UPH / 良率 / OEE）與帶刻度盤的 OEE 儀表環（明示示範遙測）。 |
| **C4** | 右側滑出詳情抽屜 | 4 分段頁籤：`規格文檔`、`多家核價對比`、`3D 結構預覽`、`關聯整機與實驗`；在 `L2` 骨架更提供常駐 `360px` 右側檢視欄。 |
| **C5** | 互動 3D 與 5 層 PCB 展台 | 離線 5 層 PCB 分層爆炸（0–100%）＋4 個引腳熱點＋拖曳旋轉；於 `http.server` 環境可一鍵切換載入本地 `../assets/models/*.glb`。 |
| **C6** | Spotlight 聚光與 Border Beam | 滑鼠追蹤徑向 Spotlight 光斑與 `G2` 焦點主卡動態 conic Border Beam 流光框。 |
| **C7** | 底部懸浮參觀導覽島 + Kiosk | 5 分鐘（300 秒）9 站雙語自動導覽、目標區塊聚光環與一鍵 Kiosk 全屏模式。 |
| **C8** | 繁中/EN 雙語 + 篩選 + Toast | 香港繁體中文／English 完整切換、多維篩選與右下角堆疊式 Sonner Toast 反饋。 |

---

## 七、獨立分支深化指引（給團隊分工開發）

拍板選定心儀流派或骨架後，可由 `design/ui-studio-v3` 切出對應專屬分支做深度產品化，避免互相覆蓋：

| 目標分支 | 深化範疇 | 切出指令 |
|---|---|---|
| `style/g2-magic-bento` | 強化 Magic Bento 便當盒微動效、卡片流光效能調優與展廳主視覺資產 | `git checkout -b style/g2-magic-bento origin/design/ui-studio-v3` |
| `style/g1-geist-linear` | 深化 Vercel Geist 零圓角線框系統、高密度鍵盤操作與技術規格表排版 | `git checkout -b style/g1-geist-linear origin/design/ui-studio-v3` |
| `style/g3-tremor-telemetry` | 串接真實產線 WebSocket/MQTT 遙測流、SCADA 告警分級與班次報表 | `git checkout -b style/g3-tremor-telemetry origin/design/ui-studio-v3` |
| `style/g4-glass-spatial` | 深化毛玻璃多層景深、淺色投影對比度校準與媒體發布展示頁 | `git checkout -b style/g4-glass-spatial origin/design/ui-studio-v3` |
| `layout/l1-kiosk-command-deck` | 專注 1080p/4K 電視牆自動輪播、無人值守 Kiosk 與 5 分鐘考察腳本 | `git checkout -b layout/l1-kiosk-command-deck origin/design/ui-studio-v3` |
| `layout/l2-sidebar-workbench` | 串接全量 `data/parts.json`（1,215 項）虛擬滾動表、ERP 報價單匯出與權限樹 | `git checkout -b layout/l2-sidebar-workbench origin/design/ui-studio-v3` |
| `layout/l3-editorial-showcase` | 深化品牌敘事章節、多語言公關素材與行動端／平板導覽體驗 | `git checkout -b layout/l3-editorial-showcase origin/design/ui-studio-v3` |
