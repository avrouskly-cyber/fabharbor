/* ==========================================================================
   FabHarbor · 智造港 — Official Cockpit Interactive Engine
   Real 1,215-Part Closure · 4 Roles (R1–R4) · 4 Styles (G1–G4) · 3 Layouts (L1–L3)
   Global ⌘K Search (T2S) · Tiered BOM Calculator + CSV · 6-Station DAG · 5-Min Tour
   ========================================================================== */
(function () {
  "use strict";

  var DRAWER = window.OHB_DRAWER || {};
  var BRIDGE = window.OHB_BRIDGE || {};
  var PARTS = DRAWER.parts || [];
  var MODELS = DRAWER.models || {};
  var EXAMPLES = DRAWER.examples || [];
  var EXTERNAL = DRAWER.external || [];
  var IDEAS = DRAWER.ideas || [];
  if (!PARTS.length) return;

  var AMZ_RATE = 7.15;
  var PART_BY_SLUG = Object.create(null);
  var PART_BY_NAME = Object.create(null);
  PARTS.forEach(function (p) {
    PART_BY_SLUG[p.slug] = p;
    PART_BY_NAME[p.name] = p;
  });

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function toSimp(s) {
    if (typeof BRIDGE.toSimp === "function") return BRIDGE.toSimp(s);
    return String(s == null ? "" : s);
  }

  function isEn() {
    return (document.documentElement.lang || "").toLowerCase().indexOf("en") === 0;
  }

  function t(zh, en) {
    return isEn() ? en : zh;
  }

  function money(v) {
    if (v == null || isNaN(v)) return t("待核實", "Unverified");
    var n = Number(v);
    return "¥" + (Math.abs(n - Math.round(n)) < 0.005 ? Math.round(n).toLocaleString() : n.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
  }

  function priceRange(lo, hi) {
    if (lo == null) return t("待核實", "Unverified");
    if (hi == null || Math.abs(hi - lo) < 0.005) return money(lo);
    return money(lo) + "–" + money(hi);
  }

  function toast(msg) {
    if (typeof window.ohbToast === "function") window.ohbToast(msg);
  }

  function isMultiChannel(p) {
    var pricedOffers = (p.offers || []).filter(function (o) { return o.priceLow != null; });
    if (pricedOffers.length >= 2) return true;
    return p.priceLow != null && p.amazon && p.amazon.usdLow != null;
  }

  function hasAmazonPrice(p) {
    return !!(p.amazon && p.amazon.usdLow != null);
  }

  /* ---------- 1.75px Inline SVG Icon Library (Zero Cheap Emoji) ---------- */
  function svgIcon(name, cls) {
    var c = 'class="fh-svg' + (cls ? " " + cls : "") + '" viewBox="0 0 24 24" aria-hidden="true"';
    var paths = {
      search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/>',
      compass: '<circle cx="12" cy="12" r="9"/><polygon points="16.2 7.8 14.1 14.1 7.8 16.2 9.9 9.9 16.2 7.8"/>',
      layers: '<polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 12 12 17 22 12"/><polyline points="2 17 12 22 22 17"/>',
      cpu: '<rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 1v5M15 1v5M9 18v5M15 18v5M1 9h5M1 15h5M18 9h5M18 15h5"/>',
      shield: '<path d="M12 2 4 5v6c0 5.5 3.4 9.8 8 11 4.6-1.2 8-5.5 8-11V5l-8-3z"/><path d="m9 12 2 2 4-4"/>',
      cube: '<path d="M12 2 3 7v10l9 5 9-5V7l-9-5z"/><path d="M3 7l9 5 9-5M12 22V12"/>',
      cart: '<circle cx="9" cy="20" r="1.5"/><circle cx="18" cy="20" r="1.5"/><path d="M3 4h2l2.4 11.2a1.5 1.5 0 0 0 1.5 1.2h8.8a1.5 1.5 0 0 0 1.5-1.2L21 7H6"/>',
      download: '<path d="M12 3v12"/><polyline points="7 10 12 15 17 10"/><path d="M4 20h16"/>',
      activity: '<polyline points="22 12 18 12 15 20 9 4 6 12 2 12"/>',
      sliders: '<line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/>',
      play: '<polygon points="6 4 20 12 6 20 6 4"/>',
      pause: '<rect x="6" y="4" width="4" height="16"/><rect x="14" y="4" width="4" height="16"/>',
      maximize: '<polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/>',
      flask: '<path d="M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6A2 2 0 0 0 19 18l-5-9V3"/>',
      book: '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v18H6.5A2.5 2.5 0 0 1 4 18.5v-13z"/><path d="M4 18.5A2.5 2.5 0 0 1 6.5 16H20"/>',
      check: '<polyline points="20 6 9 17 4 12"/>',
      alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>',
      copy: '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
      arrowRight: '<line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/>',
      refresh: '<polyline points="23 4 23 10 17 10"/><path d="M20.5 15a9 9 0 1 1-2.1-9.4L23 10"/>',
      chevLeft: '<polyline points="15 18 9 12 15 6"/>',
      chevRight: '<polyline points="9 18 15 12 9 6"/>',
      x: '<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>',
      factory: '<path d="M2 20V9l6 3V9l6 3V4h8v16H2z"/><path d="M17 8h1M17 12h1M17 16h1"/>'
    };
    return "<svg " + c + ">" + (paths[name] || paths.cube) + "</svg>";
  }

  /* ---------- Live Computed Real Dataset Metrics ---------- */
  var METRICS = (function () {
    var priced = PARTS.filter(function (p) { return p.priceLow != null; });
    var unverified = PARTS.filter(function (p) { return p.priceLow == null; });
    var verified = PARTS.filter(function (p) { return !!p.verified; });
    var amz = PARTS.filter(hasAmazonPrice);
    var multi = PARTS.filter(isMultiChannel);
    var multiOrAmz = PARTS.filter(function (p) { return isMultiChannel(p) || hasAmazonPrice(p); });
    var modelSlugs = Object.keys(MODELS);
    var withImg = PARTS.filter(function (p) { return !!p.image; });

    var groupMap = Object.create(null);
    PARTS.forEach(function (p) {
      var g = p.group || "其他";
      if (!groupMap[g]) groupMap[g] = { group: g, count: 0, priced: 0, unv: 0, sumMid: 0 };
      groupMap[g].count++;
      if (p.priceLow != null) {
        groupMap[g].priced++;
        groupMap[g].sumMid += ((p.priceLow + (p.priceHigh != null ? p.priceHigh : p.priceLow)) / 2);
      } else {
        groupMap[g].unv++;
      }
    });
    var groups = Object.keys(groupMap).map(function (k) { return groupMap[k]; })
      .sort(function (a, b) { return b.count - a.count; });

    return {
      total: PARTS.length,
      pricedCount: priced.length,
      unverified: unverified,
      unverifiedCount: unverified.length,
      verifiedCount: verified.length,
      amzCount: amz.length,
      multiCount: multi.length,
      multiOrAmzCount: multiOrAmz.length,
      modelSlugs: modelSlugs,
      modelCount: modelSlugs.length,
      imgCount: withImg.length,
      ideasCount: IDEAS.length,
      examplesCount: EXAMPLES.length,
      externalCount: EXTERNAL.length,
      groups: groups
    };
  })();

  /* ---------- Workshop Stations (Demo Telemetry for Gov DAG & Admin) ---------- */
  var STATIONS = [
    { id: "ST-01", stage: 3, x: 24, y: 24, zh: "SMT 高速貼片線", en: "SMT High-Speed Line", oee: "94.2%", uph: 420, yield: "99.5%", status: "ok", partSlug: "esp32-s3", descZh: "自動貼裝 ESP32-S3 / MCU 與 0402 阻容件，紅外回流焊曲線實時監控（示範遙測）。", descEn: "Automated SMT placement for MCU & 0402 passives with reflow thermal profiling (demo telemetry)." },
    { id: "ST-02", stage: 4, x: 222, y: 24, zh: "3D AOI 光學檢測", en: "3D AOI Inspection", oee: "96.8%", uph: 410, yield: "99.6%", status: "ok", partSlug: "raspberry-pi-5", descZh: "SPI 錫膏厚度＋3D 焊點缺陷自動複判，零漏檢出貨閘門（示範遙測）。", descEn: "SPI solder paste & 3D joint optical inspection quality gate (demo telemetry)." },
    { id: "ST-03", stage: 3, x: 420, y: 24, zh: "DIP 插件波峰焊", en: "DIP Wave Soldering", oee: "91.5%", uph: 265, yield: "99.1%", status: "warn", partSlug: "relay-module", descZh: "排針、繼電器與電源端子波峰焊，錫爐溫控 258°C 需例行點檢（示範遙測）。", descEn: "Through-hole headers & relays at 258°C wave solder; routine nozzle check scheduled (demo telemetry)." },
    { id: "ST-04", stage: 4, x: 24, y: 162, zh: "整機模組總裝", en: "Final Module Assembly", oee: "90.1%", uph: 168, yield: "99.4%", status: "ok", partSlug: "m5stack-cores3", descZh: "依 BOM 清單與 3D 結構爆炸圖完成麥克風、顯示屏與外殼裝配（示範遙測）。", descEn: "Final enclosure, audio & display integration synced with real BOM & 3D CAD (demo telemetry)." },
    { id: "ST-05", stage: 4, x: 222, y: 162, zh: "72h 高溫老化艙", en: "72h Burn-in Chamber", oee: "95.0%", uph: 160, yield: "99.3%", status: "ok", partSlug: "dht22", descZh: "45°C 恆溫滿載連續運行 72 小時，覆核 WiFi 與供電穩定性（示範遙測）。", descEn: "72-hour 45°C full-load burn-in verifying WiFi & power stability (demo telemetry)." },
    { id: "ST-06", stage: 2, x: 420, y: 162, zh: "AGV 智慧立體倉", en: "AGV Smart Warehouse", oee: "98.4%", uph: 540, yield: "100%", status: "ok", partSlug: "xiao-esp32s3-sense", descZh: "直連 1,215 項真實元器件 BOM 庫，按齊套單自動揀料送料（示範遙測）。", descEn: "Linked to 1,215-SKU BOM catalog for automated kitting & line-side AGV delivery (demo telemetry)." }
  ];
  var DAG_EDGES = [
    ["ST-06", "ST-01"],
    ["ST-01", "ST-02"],
    ["ST-02", "ST-03"],
    ["ST-03", "ST-04"],
    ["ST-04", "ST-05"]
  ];

  var PIPELINE_STAGES = [
    { no: "01", zh: "創意拆解", en: "Idea Decompose", stations: ["ST-06"] },
    { no: "02", zh: "仿真驗證", en: "Sim Gate", stations: ["ST-02"] },
    { no: "03", zh: "全球核價", en: "Global Sourcing", stations: ["ST-06"] },
    { no: "04", zh: "SMT/DIP 智造", en: "SMT / DIP Fab", stations: ["ST-01", "ST-03"] },
    { no: "05", zh: "質檢交付", en: "QA & Delivery", stations: ["ST-02", "ST-04", "ST-05"] }
  ];

  var ALERTS_DATA = [
    { id: "WO-2041", level: "warn", station: "ST-03", zh: "DIP 波峰焊助焊劑槽餘量 18%，建議班次結束前補液（示範工單）", en: "DIP flux tank at 18%; refill scheduled before shift handover (demo alert)", ack: false },
    { id: "WO-2042", level: "info", station: "ST-06", zh: "20 項元器件仍標註「價格待核實」，已列入採購覆核佇列（真實主數據）", en: "20 parts remain unverified in price book; queued for procurement audit (real data)", ack: false },
    { id: "WO-2043", level: "info", station: "ST-01", zh: "ESP32-S3 桌面語音助手 100 套試產齊套檢查完成（示範工單）", en: "100-unit pilot kitting check completed for ESP32-S3 Voice Assistant (demo alert)", ack: false }
  ];

  /* ---------- 5-Min (300s) 9-Stop Bilingual Government Tour ---------- */
  var TOUR_STOPS = [
    { sec: 35, role: "gov", tab: "bom", target: "#fh-gov-hero", zhTitle: "1. 智造港總覽與真實數據底座", enTitle: "1. FabHarbor Overview & Real Data Core", zhText: "歡迎來到 FabHarbor 智造港：全站內嵌 1,215 項真實元器件價格冊、66 件文檔級真 3D、20 個動手實驗與 ESP 7 部 19 課工程體系，所見皆真實可查。", enText: "Welcome to FabHarbor: backed by 1,215 real parts, 66 documented 3D models, 20 lab experiments, and the 7-part / 19-lesson ESP engineering course." },
    { sec: 35, role: "gov", tab: "bom", target: "#fh-gov-dag", zhTitle: "2. 五段流水線與 6 工位數字孿生", enTitle: "2. 5-Stage Pipeline & 6-Station DAG", zhText: "由創意拆解、仿真閘門、全球核價到 SMT 貼片與 72 小時老化，工位節點支援拖曳排佈並直連真實零件抽屜。", enText: "From idea decomposition and simulation gating to SMT & 72h burn-in; drag any station node and inspect linked real BOM parts." },
    { sec: 30, role: "gov", tab: "bom", target: "#fh-gov-3d", zhTitle: "3. 高精度 3D 板卡與文檔級模型", enTitle: "3. High-Precision 3D Boards & CAD", zhText: "一鍵進入樹莓派 Pi 5 / Pico 2 專屬互動板卡頁，或即時開啟 66 件依官方文檔與 STEP 重建的 3D 模型檢視器。", enText: "Launch dedicated Pi 5 & Pico 2 3D interactive pages or inspect 66 documented GLB models directly in the browser." },
    { sec: 35, role: "gov", tab: "bom", target: "#parts-sec-title", zhTitle: "4. 1,215 項全量元器件價格冊", enTitle: "4. Full 1,215-Part Price Book", zhText: "支援香港繁體與簡體互通搜尋，涵蓋主控、感測、顯示、電源與結構件；查無實價一律標「待核實」，絕不編價。", enText: "Traditional/Simplified Chinese & English unified search across all 1,215 parts; missing quotes are transparently marked unverified." },
    { sec: 35, role: "supply", tab: "bom", target: "#fh-supply-qfilter", zhTitle: "5. 多渠道核價實證與缺口鎖定", enTitle: "5. Multi-Channel Pricing & Gap Tracking", zhText: "對比淘寶、京東與 Amazon 美元價（匯率 7.15 折算），一鍵篩選多渠道已核件與 20 項待核實缺口。", enText: "Compare Taobao, JD, and Amazon USD pricing (FX 7.15) and isolate multi-channel verified parts or the 20 unverified gaps in one click." },
    { sec: 35, role: "supply", tab: "bom", target: "#fh-supply-bom", zhTitle: "6. BOM 階梯試算與 CSV 報價匯出", enTitle: "6. Tiered BOM Costing & CSV Export", zhText: "載入真實整機專案或自訂零件清單，即時核算 1 套打樣、100 套試產、1,000 套量產預估並匯出標準 CSV 報價單。", enText: "Load real project BOMs or custom parts to compute 1 / 100 / 1,000 unit tiered estimates and export ready-to-use CSV quote sheets." },
    { sec: 35, role: "dev", tab: "pipeline", target: "#panel-pipeline", zhTitle: "7. AI 硬件創意流水線與仿真閘門", enTitle: "7. AI Hardware Pipeline & Sim Gate", zhText: "一句話拆解需求、30 個創意點子與火花碰撞器，所有方案必須通過買前仿真驗證方可進入採購。", enText: "Decompose ideas locally or with BYOK AI, explore 30 hardware ideas, and enforce pre-procurement simulation validation." },
    { sec: 30, role: "dev", tab: "pcb", target: "#panel-pcb", zhTitle: "8. PCB 下單前 14 問工程檢查卡", enTitle: "8. PCB 14-Question Pre-Order Checklist", zhText: "投板前逐項覆核供電、復位、天線淨空與封裝引腳，杜絕低級改板浪費。", enText: "Verify power rails, reset circuits, RF keep-out, and pinouts with 14 structured questions before sending Gerbers to fab." },
    { sec: 30, role: "admin", tab: "bom", target: "#fh-admin-publish", zhTitle: "9. 後台稽核、實驗室與多風格發布", enTitle: "9. Master Data Audit, Labs & Style Publish", zhText: "即時稽核 1,215 項主數據品質，直達 20 實驗與 ESP 7 部 19 課，並可一鍵切換 G1–G4 風格與 L1–L3 佈局。", enText: "Audit 1,215-part data quality live, launch the 20-experiment lab & ESP course, and switch G1–G4 styles or L1–L3 layouts anytime." }
  ];

  /* ---------- Runtime State ---------- */
  var cfg = window.FABHARBOR_CONFIG || { style: "g2", layout: "l1", role: "gov" };
  var state = {
    style: cfg.style || "g2",
    layout: cfg.layout || "l1",
    role: cfg.role || "gov",
    selectedStage: 0,
    selectedStation: "ST-01",
    dagPaused: false,
    dagDragged: false,
    stationPos: {},
    bomItems: [],
    bomSourceTitle: "",
    activeQFilter: "all",
    wallFilter: "all",
    wallQuery: "",
    alertFilter: "all",
    tourOpen: false,
    tourMinimized: true,
    tourPlaying: false,
    tourStop: 0,
    tourRemain: 300,
    tourTimer: null,
    kiosk: false,
    cmdOpen: false,
    cmdIndex: 0,
    cmdResults: []
  };

  STATIONS.forEach(function (s) {
    state.stationPos[s.id] = { x: s.x, y: s.y };
  });

  /* Seed BOM calculator with the first rich real example project */
  function loadExampleIntoBom(exampleIdx) {
    var ex = EXAMPLES[exampleIdx] || EXAMPLES[0];
    if (!ex) return;
    state.bomSourceTitle = ex.title;
    state.bomItems = (ex.bom || []).map(function (row) {
      var p = PART_BY_NAME[row.name] || PARTS.find(function (x) { return toSimp(x.name) === toSimp(row.name); });
      return {
        slug: p ? p.slug : "",
        name: p ? p.name : row.name,
        qty: Math.max(1, Number(row.qty) || 1),
        optional: !!row.optional
      };
    });
  }
  loadExampleIntoBom(EXAMPLES.length > 2 ? 2 : 0);

  /* ---------- Style / Layout / Role Synchronizers ---------- */
  function syncUrlParams() {
    try {
      var u = new URL(window.location.href);
      u.searchParams.set("style", state.style);
      u.searchParams.set("layout", state.layout);
      u.searchParams.set("role", state.role);
      history.replaceState(null, "", u.pathname + "?" + u.searchParams.toString() + u.hash);
    } catch (e) {}
  }

  function applyConfigAttrs(pushUrl) {
    var html = document.documentElement;
    html.dataset.fhStyle = state.style;
    html.dataset.fhLayout = state.layout;
    html.dataset.fhRole = state.role;
    if (pushUrl) syncUrlParams();
    updateRolePanels();
    updateSwitchersUI();
    updateL2Inspector();
    updatePublishConsole();
    if (typeof window.__ohbMovePill === "function") {
      setTimeout(window.__ohbMovePill, 80);
    }
    requestAnimationFrame(drawDagEdges);
  }

  function setStyle(s, pushUrl) {
    if (!/^g[1-4]$/.test(s)) return;
    state.style = s;
    applyConfigAttrs(pushUrl !== false);
    toast(t("已切換風格：" + s.toUpperCase(), "Style switched: " + s.toUpperCase()));
  }

  function setLayout(l, pushUrl) {
    if (!/^l[1-3]$/.test(l)) return;
    state.layout = l;
    applyConfigAttrs(pushUrl !== false);
    toast(t("已切換佈局：" + l.toUpperCase(), "Layout switched: " + l.toUpperCase()));
  }

  function setRole(r, pushUrl) {
    if (!/^(gov|supply|dev|admin)$/.test(r)) return;
    state.role = r;
    applyConfigAttrs(pushUrl !== false);
    if (r === "dev" && typeof window.__ohbShowTab === "function") {
      // keep user control, don't force scroll away from dev cockpit
    }
  }

  /* ---------- Build Structural Shell & Topbar Enhancements ---------- */
  function mountBackdropAndTopbar() {
    var bg = document.createElement("div");
    bg.className = "fh-bg-layer";
    bg.setAttribute("aria-hidden", "true");
    var amb = document.createElement("div");
    amb.className = "fh-ambient-layer";
    amb.setAttribute("aria-hidden", "true");
    amb.innerHTML = '<div class="fh-orb fh-orb-1"></div><div class="fh-orb fh-orb-2"></div><div class="fh-orb fh-orb-3"></div>';
    document.body.insertBefore(amb, document.body.firstChild);
    document.body.insertBefore(bg, document.body.firstChild);

    var topbarIn = document.querySelector(".topbar-in");
    if (topbarIn) {
      var cmdBtn = document.createElement("button");
      cmdBtn.type = "button";
      cmdBtn.className = "fh-cmd-trigger";
      cmdBtn.id = "fhCmdTrigger";
      cmdBtn.setAttribute("aria-label", t("全局搜尋 (⌘K)", "Global Search (⌘K)"));
      cmdBtn.innerHTML = svgIcon("search", "fh-svg-sm") +
        '<span class="fh-cmd-label">' + esc(t("搜尋 1,215 零件 / 指令", "Search 1,215 parts")) + '</span>' +
        '<kbd class="fh-kbd">⌘K</kbd>';
      cmdBtn.addEventListener("click", openCmd);

      var scadaClock = document.createElement("span");
      scadaClock.className = "fh-scada-clock";
      scadaClock.id = "fhScadaClock";
      scadaClock.innerHTML = '<span class="fh-pulse-dot" aria-hidden="true"></span><span id="fhClockTxt">--:--:-- HKT</span>';

      var stylePill = document.createElement("button");
      stylePill.type = "button";
      stylePill.className = "fh-topbar-pill";
      stylePill.id = "fhTopbarPresetPill";
      stylePill.title = t("前往風格與佈局發布控制台", "Open Style & Layout Publish Console");
      stylePill.innerHTML = '<span class="fh-dot"></span><span id="fhTopbarPresetTxt">G2 · L1</span>';
      stylePill.addEventListener("click", function () {
        setRole("admin");
        var pub = document.getElementById("fh-admin-publish");
        if (pub) pub.scrollIntoView({ behavior: "smooth", block: "start" });
      });

      var seg = topbarIn.querySelector(".seg");
      if (seg) {
        topbarIn.insertBefore(scadaClock, seg);
        topbarIn.insertBefore(cmdBtn, seg);
        topbarIn.insertBefore(stylePill, seg);
      } else {
        topbarIn.appendChild(cmdBtn);
      }
    }

    // G3 Industrial SCADA Ticker Banner right after topbar
    var topbar = document.querySelector(".topbar");
    if (topbar) {
      var ticker = document.createElement("div");
      ticker.className = "fh-g3-ticker";
      ticker.setAttribute("aria-label", "SCADA Telemetry Marquee");
      var items = [
        "SYS:FABHARBOR-HK-01 <b>ONLINE</b>",
        "BOM-DB <b>" + METRICS.total + "</b> SKUS (" + METRICS.pricedCount + " PRICED)",
        "MULTI-CH <b>" + METRICS.multiOrAmzCount + "</b> VERIFIED",
        "CAD-3D <b>" + METRICS.modelCount + "</b> DOC-BACKED GLB",
        '<span class="fh-warn">AUDIT-GAP: ' + METRICS.unverifiedCount + " UNVERIFIED</span>",
        "DEMO-OEE <b>92.4%</b> · YIELD <b>99.3%</b> · UPH <b>420</b>",
        "ESP-COURSE <b>7 PARTS / 19 LESSONS</b> · LAB <b>20 EXP</b>"
      ].join(" &nbsp;|&nbsp; ");
      ticker.innerHTML = '<div class="fh-g3-ticker-track"><span>' + items + '</span><span>' + items + "</span></div>";
      topbar.parentNode.insertBefore(ticker, topbar.nextSibling);
    }

    // Start SCADA HKT Clock
    function tickClock() {
      var el = document.getElementById("fhClockTxt");
      if (!el) return;
      try {
        var now = new Date();
        el.textContent = now.toLocaleTimeString("en-GB", { hour12: false, timeZone: "Asia/Hong_Kong" }) + " HKT";
      } catch (e) {
        el.textContent = new Date().toTimeString().slice(0, 8) + " HKT";
      }
    }
    tickClock();
    setInterval(tickClock, 1000);
  }

  function mountLayoutFrame() {
    var wrap = document.querySelector(".wrap");
    if (!wrap) return null;

    var frame = document.createElement("div");
    frame.className = "fh-l2-frame";
    frame.id = "fhL2Frame";

    var sidebar = document.createElement("aside");
    sidebar.className = "fh-l2-sidebar";
    sidebar.id = "fhL2Sidebar";
    sidebar.setAttribute("aria-label", t("工作台側欄導航", "Workbench Sidebar"));

    var rail = document.createElement("nav");
    rail.className = "fh-l3-rail";
    rail.id = "fhL3Rail";
    rail.setAttribute("aria-label", t("展廳章節進度軌", "Editorial Chapter Rail"));

    var center = document.createElement("div");
    center.className = "fh-l2-center";

    var inspector = document.createElement("aside");
    inspector.className = "fh-l2-inspector";
    inspector.id = "fhL2Inspector";
    inspector.setAttribute("aria-label", t("右側檢視摘要", "Inspector Summary"));

    wrap.parentNode.insertBefore(frame, wrap);
    center.appendChild(wrap);
    frame.appendChild(sidebar);
    frame.appendChild(rail);
    frame.appendChild(center);
    frame.appendChild(inspector);

    var cockpitRoot = document.createElement("div");
    cockpitRoot.id = "fh-cockpit-root";
    var maintabs = wrap.querySelector(".maintabs");
    if (maintabs) wrap.insertBefore(cockpitRoot, maintabs);
    else wrap.insertBefore(cockpitRoot, wrap.firstChild);

    renderL2Sidebar();
    renderL3Rail();
    return cockpitRoot;
  }

  function renderL2Sidebar() {
    var el = document.getElementById("fhL2Sidebar");
    if (!el) return;
    el.innerHTML =
      '<div class="fh-side-group">' +
        '<div class="fh-side-label">' + esc(t("角色場景 R1–R4", "Role Scenarios R1–R4")) + '</div>' +
        sideRoleBtn("gov", "compass", t("對外參觀展示", "Gov Showcase"), "R1") +
        sideRoleBtn("supply", "cart", t("供應鏈與採購", "Supply & BOM"), "R2") +
        sideRoleBtn("dev", "cpu", t("開發者與工程", "Developer & CAD"), "R3") +
        sideRoleBtn("admin", "sliders", t("後台營運管理", "Ops & Admin"), "R4") +
      '</div>' +
      '<div class="fh-side-group">' +
        '<div class="fh-side-label">' + esc(t("核心業務工作區", "Core Workspaces")) + '</div>' +
        '<button type="button" class="fh-side-item" data-fh-jump-tab="bom"><span class="fh-side-item-l">' + svgIcon("layers", "fh-svg-sm") + '<span>' + esc(t("BOM 價格冊", "BOM Price Book")) + '</span></span><span class="fh-side-count">' + METRICS.total + '</span></button>' +
        '<button type="button" class="fh-side-item" data-fh-jump-tab="pipeline"><span class="fh-side-item-l">' + svgIcon("activity", "fh-svg-sm") + '<span>' + esc(t("AI 創意流水線", "AI Idea Pipeline")) + '</span></span><span class="fh-side-count">' + METRICS.ideasCount + '</span></button>' +
        '<button type="button" class="fh-side-item" data-fh-jump-tab="pcb"><span class="fh-side-item-l">' + svgIcon("shield", "fh-svg-sm") + '<span>' + esc(t("PCB 14 問檢查卡", "PCB 14-Q Check")) + '</span></span><span class="fh-side-count">14</span></button>' +
        '<a class="fh-side-item" href="lab.html"><span class="fh-side-item-l">' + svgIcon("flask", "fh-svg-sm") + '<span>' + esc(t("動手實驗室", "Hands-on Lab")) + '</span></span><span class="fh-side-count">20</span></a>' +
        '<a class="fh-side-item" href="esp.html"><span class="fh-side-item-l">' + svgIcon("book", "fh-svg-sm") + '<span>' + esc(t("ESP 工程課", "ESP Course")) + '</span></span><span class="fh-side-count">19</span></a>' +
      '</div>' +
      '<div class="fh-side-group">' +
        '<div class="fh-side-label">' + esc(t("快捷操作", "Quick Actions")) + '</div>' +
        '<button type="button" class="fh-btn soft sm" data-fh-open-cmd>' + svgIcon("search", "fh-svg-sm") + ' ' + esc(t("⌘K 全局命令面板", "⌘K Command Palette")) + '</button>' +
        '<button type="button" class="fh-btn ghost sm" data-fh-start-tour>' + svgIcon("play", "fh-svg-sm") + ' ' + esc(t("5 分鐘參觀導覽", "5-Min Guided Tour")) + '</button>' +
      '</div>';
  }

  function sideRoleBtn(role, icon, label, code) {
    var active = state.role === role;
    return '<button type="button" class="fh-side-item' + (active ? " active" : "") + '" data-fh-set-role="' + role + '" aria-current="' + active + '">' +
      '<span class="fh-side-item-l">' + svgIcon(icon, "fh-svg-sm") + '<span>' + esc(label) + '</span></span>' +
      '<span class="fh-side-count">' + code + '</span></button>';
  }

  function renderL3Rail() {
    var el = document.getElementById("fhL3Rail");
    if (!el) return;
    var chapters = [
      { no: "01", label: t("智造港總覽", "Overview"), sel: "#fh-cockpit-root" },
      { no: "02", label: t("產線與 3D", "Pipeline & 3D"), sel: "#fh-gov-dag" },
      { no: "03", label: t("1,215 零件冊", "1,215 Parts"), sel: "#parts-sec-title", tab: "bom" },
      { no: "04", label: t("創意與仿真", "Ideas & Sim"), sel: "#panel-pipeline", tab: "pipeline" },
      { no: "05", label: t("PCB 14 問", "PCB Checklist"), sel: "#panel-pcb", tab: "pcb" }
    ];
    el.innerHTML = '<div class="fh-l3-rail-title">' + esc(t("展廳章節", "Chapters")) + '</div>' +
      chapters.map(function (c, i) {
        return '<button type="button" class="fh-chapter-link' + (i === 0 ? " active" : "") + '" data-fh-chapter="' + esc(c.sel) + '"' + (c.tab ? ' data-fh-chapter-tab="' + c.tab + '"' : "") + '>' +
          '<span class="fh-chapter-no">' + c.no + '</span><span>' + esc(c.label) + '</span></button>';
      }).join("");
  }

  function updateL2Inspector() {
    var el = document.getElementById("fhL2Inspector");
    if (!el) return;
    var bomCalc = computeBomTotals();
    var st = STATIONS.find(function (s) { return s.id === state.selectedStation; }) || STATIONS[0];
    el.innerHTML =
      '<div class="fh-insp-card">' +
        '<h4><span>' + esc(t("工作台檢視摘要", "Live Inspector")) + '</span><span class="fh-code-tag">' + state.style.toUpperCase() + " · " + state.layout.toUpperCase() + '</span></h4>' +
        '<div class="fh-insp-row"><span>' + esc(t("當前角色", "Active Role")) + '</span><b>' + esc(roleLabel(state.role)) + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("元器件總數", "Total Parts")) + '</span><b>' + METRICS.total.toLocaleString() + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("已計價 / 待核實", "Priced / Gaps")) + '</span><b>' + METRICS.pricedCount + " / " + METRICS.unverifiedCount + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("文檔級 3D", "3D Models")) + '</span><b>' + METRICS.modelCount + '</b></div>' +
      '</div>' +
      '<div class="fh-insp-card">' +
        '<h4><span>' + esc(t("BOM 試算單摘要", "BOM Quote Summary")) + '</span><span class="fh-badge">' + state.bomItems.length + '</span></h4>' +
        '<div class="fh-insp-row"><span>' + esc(t("來源方案", "Source")) + '</span><b>' + esc(state.bomSourceTitle || t("自訂清單", "Custom")) + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("1 套打樣", "1 Unit")) + '</span><b>' + esc(priceRange(bomCalc.low, bomCalc.high)) + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("100 套試產", "100 Units")) + '</span><b>' + esc(priceRange(bomCalc.low * 100 * 0.88, bomCalc.high * 100 * 0.88)) + '</b></div>' +
        '<div style="margin-top:8px;display:flex;gap:6px"><button type="button" class="fh-btn soft sm" style="flex:1" data-fh-set-role="supply">' + esc(t("打開試算器", "Open Calc")) + '</button>' +
        '<button type="button" class="fh-btn ghost sm" data-fh-export-csv>' + svgIcon("download", "fh-svg-sm") + ' CSV</button></div>' +
      '</div>' +
      '<div class="fh-insp-card">' +
        '<h4><span>' + esc(t("焦點工位（示範）", "Focus Station (Demo)")) + '</span><span class="fh-code-tag">' + st.id + '</span></h4>' +
        '<div class="fh-insp-row"><span>' + esc(t("工位", "Station")) + '</span><b>' + esc(t(st.zh, st.en)) + '</b></div>' +
        '<div class="fh-insp-row"><span>OEE / UPH</span><b>' + st.oee + " · " + st.uph + '</b></div>' +
        '<div class="fh-insp-row"><span>' + esc(t("良率", "Yield")) + '</span><b>' + st.yield + '</b></div>' +
      '</div>';
  }

  function roleLabel(r) {
    var map = {
      gov: t("對外參觀展示", "Gov Showcase"),
      supply: t("供應鏈與採購", "Supply & Procurement"),
      dev: t("開發者與工程", "Developer & Engineering"),
      admin: t("後台營運管理", "Ops & Admin")
    };
    return map[r] || r;
  }

  /* ---------- Render Main Cockpit Root ---------- */
  function renderCockpit(root) {
    root.innerHTML =
      renderRoleBarHtml() +
      '<div class="fh-role-view" id="fh-role-gov" data-fh-role-panel="gov">' + renderGovHtml() + '</div>' +
      '<div class="fh-role-view" id="fh-role-supply" data-fh-role-panel="supply" hidden>' + renderSupplyHtml() + '</div>' +
      '<div class="fh-role-view" id="fh-role-dev" data-fh-role-panel="dev" hidden>' + renderDevHtml() + '</div>' +
      '<div class="fh-role-view" id="fh-role-admin" data-fh-role-panel="admin" hidden>' + renderAdminHtml() + '</div>';

    bindDagInteractions();
    renderBomTable();
    render3dWall();
    renderAdminAlerts();
    updateRolePanels();
    updateSwitchersUI();
    updateL2Inspector();
    updatePublishConsole();
    requestAnimationFrame(drawDagEdges);
  }

  function renderRoleBarHtml() {
    var roles = [
      { id: "gov", code: "R1", icon: "compass", zh: "對外參觀展示", en: "Gov Showcase" },
      { id: "supply", code: "R2", icon: "cart", zh: "供應鏈與採購", en: "Supply & BOM" },
      { id: "dev", code: "R3", icon: "cpu", zh: "開發者與工程", en: "Developer & CAD" },
      { id: "admin", code: "R4", icon: "sliders", zh: "後台營運管理", en: "Ops & Admin" }
    ];
    return '<div class="fh-rolebar" role="region" aria-label="' + esc(t("四大角色場景切換", "Role Scenario Switcher")) + '">' +
      '<div class="fh-role-tabs" role="tablist">' +
      roles.map(function (r) {
        var on = state.role === r.id;
        return '<button type="button" class="fh-role-btn" role="tab" data-fh-set-role="' + r.id + '" aria-selected="' + on + '">' +
          svgIcon(r.icon, "fh-svg-sm") +
          '<span class="fh-rcode">' + r.code + '</span>' +
          '<span>' + esc(t(r.zh, r.en)) + '</span></button>';
      }).join("") +
      '</div>' +
      '<div class="fh-role-meta">' +
        '<div class="fh-style-switcher" role="group" aria-label="' + esc(t("視覺風格", "Visual Style")) + '">' +
          ["g1", "g2", "g3", "g4"].map(function (g) {
            return '<button type="button" class="fh-mini-btn" data-fh-set-style="' + g + '" aria-pressed="' + (state.style === g) + '">' + g.toUpperCase() + '</button>';
          }).join("") +
        '</div>' +
        '<div class="fh-style-switcher" role="group" aria-label="' + esc(t("佈局骨架", "Layout")) + '">' +
          ["l1", "l2", "l3"].map(function (l) {
            return '<button type="button" class="fh-mini-btn" data-fh-set-layout="' + l + '" aria-pressed="' + (state.layout === l) + '">' + l.toUpperCase() + '</button>';
          }).join("") +
        '</div>' +
      '</div>' +
    '</div>';
  }

  /* ---------- R1: GOV Showcase HTML ---------- */
  function renderGovHtml() {
    var kpis = [
      { idx: "01", val: METRICS.total.toLocaleString(), lab: t("真實元器件價格冊", "Real Parts Catalog"), tone: "accent", act: 'data-fh-jump-tab="bom"' },
      { idx: "02", val: METRICS.pricedCount.toLocaleString(), lab: t("已核實／公開計價", "Priced & Sourced"), tone: "ok", act: 'data-fh-jump-tab="bom"' },
      { idx: "03", val: METRICS.multiOrAmzCount + "+", lab: t("多渠道／Amazon 已核", "Multi-Channel / Amz"), tone: "blue", act: 'data-fh-set-role="supply"' },
      { idx: "04", val: String(METRICS.modelCount), lab: t("文檔級真 3D 模型", "Documented 3D GLB"), tone: "accent", act: 'data-fh-set-role="dev"' },
      { idx: "05", val: "20", lab: t("互動動手實驗室", "Hands-on 3D Labs"), tone: "amber", href: "lab.html" },
      { idx: "06", val: t("7 部 19 課", "7 Parts / 19"), lab: t("ESP32 工程課程體系", "ESP32 Engineering"), tone: "ok", href: "esp.html" }
    ];

    var featured3dSlugs = ["esp32-s3", "raspberry-pi-5", "m5stack-cores3", "xiao-esp32s3-sense", "max98357", "hc-sr04"]
      .filter(function (s) { return !!MODELS[s]; });
    var pi5Part = PART_BY_SLUG["raspberry-pi-5"];
    var picoPart = PART_BY_SLUG["raspberry-pi-pico"] || PART_BY_SLUG["esp32-s3"];

    return '<div class="fh-bento-grid" id="fh-gov-hero">' +
      '<section class="fh-panel fh-spotlight fh-hero-card">' +
        '<span class="fh-beam-ring" aria-hidden="true"></span>' +
        '<div>' +
          '<div class="fh-chapter-eyebrow">CHAPTER 01 · SMART FACTORY COMMAND</div>' +
          '<div class="fh-hero-top">' +
            '<span class="fh-badge">' + svgIcon("factory", "fh-svg-sm") + ' ' + esc(t("FabHarbor · 智造港正式站", "FabHarbor Official Platform")) + '</span>' +
            '<span class="fh-code-tag">SYS-01 · HK-READY</span>' +
          '</div>' +
          '<h1 style="margin-top:12px">' + esc(t("由一粒元器件，", "From a single component, ")) + '<span class="fh-hero-grad">' + esc(t("到一座智慧工廠。", "to a smart factory.")) + '</span></h1>' +
          '<p class="fh-hero-desc" style="margin-top:8px">' + esc(t(
            "香港智慧硬件全閉環工作台：直連 1,215 項真實元器件價格冊、淘寶／京東／Amazon 多渠道核價、66 件有文檔依據真 3D、AI 硬體創意拆解與買前仿真閘門，面向政府參觀、採購核算、工程研發與中控營運四大場景。",
            "Full-closure Hong Kong smart-hardware workbench connecting 1,215 real parts, multi-channel pricing, 66 documented 3D models, AI idea decomposition, and simulation-gated procurement across 4 dedicated operational roles."
          )) + '</p>' +
        '</div>' +
        '<div class="fh-hero-actions">' +
          '<button type="button" class="fh-btn" data-fh-start-tour>' + svgIcon("play", "fh-svg-sm") + ' ' + esc(t("啟動 5 分鐘參觀導覽", "Start 5-Min Guided Tour")) + '</button>' +
          '<button type="button" class="fh-btn ghost" data-fh-jump-tab="bom">' + svgIcon("layers", "fh-svg-sm") + ' ' + esc(t("檢視 1,215 零件冊", "Browse 1,215 Parts")) + '</button>' +
          '<button type="button" class="fh-btn ghost" data-fh-open-cmd>' + svgIcon("search", "fh-svg-sm") + ' ' + esc(t("全局搜尋 ⌘K", "Command ⌘K")) + '</button>' +
        '</div>' +
      '</section>' +
      '<div class="fh-kpi-grid" aria-label="' + esc(t("實測核心數據", "Calibrated Platform KPIs")) + '">' +
        kpis.map(function (k) {
          var inner = '<div class="fh-kpi-idx"><span>KPI-' + k.idx + '</span>' + svgIcon("arrowRight", "fh-svg-sm") + '</div>' +
            '<div class="fh-kpi-val' + (k.tone === "accent" ? " accent" : "") + '">' + esc(k.val) + '</div>' +
            '<div class="fh-kpi-lab">' + esc(k.lab) + '</div>';
          if (k.href) {
            return '<a class="fh-kpi-card fh-spotlight" data-tone="' + k.tone + '" href="' + k.href + '" style="text-decoration:none;color:inherit">' + inner + '</a>';
          }
          return '<button type="button" class="fh-kpi-card fh-spotlight" data-tone="' + k.tone + '" ' + k.act + '>' + inner + '</button>';
        }).join("") +
      '</div>' +
    '</div>' +

    '<div class="fh-split-2">' +
      /* Interactive 5-Stage Pipeline + 6-Station Draggable DAG */
      '<section class="fh-panel fh-spotlight" id="fh-gov-dag">' +
        '<div class="fh-chapter-eyebrow">CHAPTER 02 · DIGITAL TWIN PIPELINE</div>' +
        '<div class="fh-panel-head">' +
          '<div>' +
            '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("activity") + ' ' + esc(t("五段流水線 × 6 工位節點連線 DAG", "5-Stage Pipeline & 6-Station DAG")) + '</h2>' +
            '<p class="fh-panel-sub">' + esc(t("點擊段位高亮關聯工位；滑鼠／觸控可拖曳工位節點並即時重繪流動連線（工位遙測為示範數據，關聯零件為真實庫存）。", "Click stages to highlight stations; drag nodes to redraw live flow paths (station telemetry is demo data; linked parts are real).")) + '</p>' +
          '</div>' +
          '<div style="display:flex;gap:6px;align-items:center">' +
            '<span class="fh-code-tag">DAG-02</span>' +
            '<button type="button" class="fh-btn ghost sm" id="fhDagPause">' + svgIcon("pause", "fh-svg-sm") + ' ' + esc(t("暫停流光", "Pause")) + '</button>' +
            '<button type="button" class="fh-btn ghost sm" id="fhDagReset">' + svgIcon("refresh", "fh-svg-sm") + ' ' + esc(t("重置佈局", "Reset")) + '</button>' +
          '</div>' +
        '</div>' +
        '<div class="fh-stage-strip" id="fhStageStrip">' +
          PIPELINE_STAGES.map(function (st, idx) {
            return '<button type="button" class="fh-stage-pill' + (idx === state.selectedStage ? " active" : "") + '" data-fh-stage="' + idx + '">' +
              '<span class="fh-sno">' + st.no + '</span><span>' + esc(t(st.zh, st.en)) + '</span></button>';
          }).join("") +
        '</div>' +
        '<div class="fh-dag-wrap" id="fhDagWrap">' +
          '<svg class="fh-dag-svg" id="fhDagSvg"></svg>' +
          STATIONS.map(function (st) {
            var pos = state.stationPos[st.id];
            return '<div class="fh-dag-node' + (st.id === state.selectedStation ? " selected" : "") + '" data-fh-station="' + st.id + '" style="left:' + pos.x + 'px;top:' + pos.y + 'px" tabindex="0" role="button" aria-label="' + esc(st.id + " " + t(st.zh, st.en)) + '">' +
              '<div class="fh-dag-node-top"><span>' + st.id + '</span><span class="fh-status-dot' + (st.status === "warn" ? " amber" : "") + '"></span></div>' +
              '<div class="fh-dag-node-name">' + esc(t(st.zh, st.en)) + '</div>' +
              '<div class="fh-dag-node-metrics"><span>OEE ' + st.oee + '</span><span>' + st.uph + ' UPH</span></div>' +
            '</div>';
          }).join("") +
        '</div>' +
        '<div class="fh-dag-detail" id="fhDagDetail"></div>' +
      '</section>' +

      /* Interactive 3D Board Showcase Card */
      '<section class="fh-panel fh-spotlight" id="fh-gov-3d">' +
        '<div class="fh-chapter-eyebrow">CHAPTER 03 · 3D HARDWARE STAGE</div>' +
        '<div class="fh-panel-head">' +
          '<div>' +
            '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("cube") + ' ' + esc(t("互動 3D 板卡與元件展台", "Interactive 3D Boards & CAD Stage")) + '</h2>' +
            '<p class="fh-panel-sub">' + esc(t("直達高精度互動開發板專頁，或即時在頁內啟動 " + METRICS.modelCount + " 件文檔級真 3D 檢視器。", "Jump to high-precision board viewers or open " + METRICS.modelCount + " documented GLB 3D modals inline.")) + '</p>' +
          '</div>' +
          '<span class="fh-code-tag">CAD-03 · ' + METRICS.modelCount + ' GLB</span>' +
        '</div>' +
        '<div class="fh-3d-boards">' +
          '<a class="fh-board-card" href="assets/kaataa-pi5/index.html" target="_blank" rel="noopener">' +
            '<div class="fh-board-visual"><span class="fh-board-chip">3D BOARD</span>' +
            (pi5Part && pi5Part.image ? '<img src="' + esc(pi5Part.image) + '" alt="Raspberry Pi 5">' : svgIcon("cpu", "fh-svg-lg")) + '</div>' +
            '<div><div class="fh-board-title">Raspberry Pi 5</div><div class="fh-board-meta">' + esc(t("高精度互動板卡專頁 ↗", "High-Precision 3D Page ↗")) + '</div></div>' +
          '</a>' +
          '<a class="fh-board-card" href="assets/kaataa-pico2/index.html" target="_blank" rel="noopener">' +
            '<div class="fh-board-visual"><span class="fh-board-chip">3D BOARD</span>' +
            (picoPart && picoPart.image ? '<img src="' + esc(picoPart.image) + '" alt="Raspberry Pi Pico 2">' : svgIcon("cpu", "fh-svg-lg")) + '</div>' +
            '<div><div class="fh-board-title">Raspberry Pi Pico 2</div><div class="fh-board-meta">' + esc(t("高精度互動板卡專頁 ↗", "High-Precision 3D Page ↗")) + '</div></div>' +
          '</a>' +
        '</div>' +
        '<div class="fh-3d-quick-list">' +
          featured3dSlugs.map(function (slug) {
            var p = PART_BY_SLUG[slug];
            var m = MODELS[slug];
            if (!p || !m) return "";
            return '<button type="button" class="fh-3d-quick-btn" data-model3d="' + esc(slug) + '" data-model3d-name="' + esc(p.name) + '" data-model3d-img="' + esc(p.image || "") + '">' +
              (p.image ? '<img src="' + esc(p.image) + '" alt="' + esc(p.name) + '" loading="lazy">' : '') +
              '<div class="fh-3d-quick-txt"><b>' + esc(p.name) + '</b><span>' + (m.dimsMm ? m.dimsMm[1] + "×" + m.dimsMm[0] + "mm · 3D" : "3D GLB") + '</span></div>' +
            '</button>';
          }).join("") +
        '</div>' +
        '<div style="margin-top:10px;display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">' +
          '<span style="font-size:12px;color:var(--muted)">' + esc(t("僅展示具官方／開源文檔依據之 3D 結構。", "Only doc-backed CAD models are rendered.")) + '</span>' +
          '<button type="button" class="fh-btn soft sm" data-fh-set-role="dev">' + esc(t("瀏覽全部 " + METRICS.modelCount + " 件 3D 牆 →", "View All " + METRICS.modelCount + " 3D Models →")) + '</button>' +
        '</div>' +
      '</section>' +
    '</div>';
  }

  /* ---------- R2: SUPPLY · Procurement & BOM Tier Calculator HTML ---------- */
  function renderSupplyHtml() {
    var catPalette = ["var(--accent)", "var(--blue)", "var(--amber)", "#0f766e", "#6366f1", "#d97706", "#64748b"];
    var topGroups = METRICS.groups.slice(0, 6);
    var otherCount = METRICS.groups.slice(6).reduce(function (a, g) { return a + g.count; }, 0);

    return '<section class="fh-panel fh-spotlight" id="fh-supply-bom">' +
      '<div class="fh-panel-head">' +
        '<div>' +
          '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("cart") + ' ' + esc(t("真實 BOM 批量階梯試算器與報價匯出", "Real BOM Tiered Cost Calculator & CSV Quote")) + '</h2>' +
          '<p class="fh-panel-sub">' + esc(t("載入真實整機專案或自 1,215 零件庫選料加入，即時計算 1 套打樣 / 100 套試產（×0.88 預估）/ 1,000 套量產（×0.76 預估）、對比多渠道差價並匯出標準 CSV 報價單。", "Load real project BOMs or add any of 1,215 parts to compute 1 / 100 / 1,000 unit tiered estimates, multi-channel spreads, and export CSV quotes.")) + '</p>' +
        '</div>' +
        '<div style="display:flex;gap:8px;flex-wrap:wrap">' +
          '<span class="fh-code-tag">BOM-04</span>' +
          '<button type="button" class="fh-btn sm" id="fhExportCsvBtn" data-fh-export-csv>' + svgIcon("download", "fh-svg-sm") + ' ' + esc(t("匯出 CSV 報價單", "Export CSV Quote")) + '</button>' +
        '</div>' +
      '</div>' +
      '<div class="fh-supply-controls">' +
        '<select class="fh-select" id="fhBomPreset" aria-label="' + esc(t("載入整機專案 BOM", "Load Project BOM")) + '">' +
          EXAMPLES.map(function (ex, idx) {
            return '<option value="ex:' + idx + '"' + (ex.title === state.bomSourceTitle ? " selected" : "") + '>' + esc(t("整機：", "Build: ") + ex.title + " (" + (ex.bom || []).length + ")") + '</option>';
          }).join("") +
          IDEAS.slice(0, 12).map(function (id) {
            return '<option value="idea:' + id.id + '">' + esc(t("創意：", "Idea: ") + id.title + " (" + (id.bom || []).length + ")") + '</option>';
          }).join("") +
        '</select>' +
        '<div class="fh-add-wrap">' +
          '<input type="search" class="fh-input" id="fhBomAddSearch" placeholder="' + esc(t("搜尋 1,215 零件加入試算單（支援繁簡／英文）…", "Search 1,215 parts to add to BOM…")) + '" aria-label="' + esc(t("搜尋零件加入 BOM", "Search part to add")) + '">' +
          '<div class="fh-add-dropdown" id="fhBomAddDrop" hidden></div>' +
        '</div>' +
        '<button type="button" class="fh-btn ghost sm" id="fhBomClear">' + esc(t("清空清單", "Clear")) + '</button>' +
      '</div>' +
      '<div class="fh-tier-grid" id="fhBomTiers"></div>' +
      '<div class="fh-table-wrap"><table class="fh-table"><thead><tr>' +
        '<th>' + esc(t("元器件名稱", "Component")) + '</th>' +
        '<th>' + esc(t("數量", "Qty")) + '</th>' +
        '<th class="num">' + esc(t("國內單價 (CNY)", "CNY Unit")) + '</th>' +
        '<th class="num">' + esc(t("Amazon 對標", "Amazon Equiv")) + '</th>' +
        '<th class="num">' + esc(t("渠道價差", "Spread")) + '</th>' +
        '<th class="num">' + esc(t("100 套小計", "100u Est.")) + '</th>' +
        '<th></th>' +
      '</tr></thead><tbody id="fhBomBody"></tbody></table></div>' +
      '<div id="fhBomGapAlert"></div>' +
    '</section>' +

    '<section class="fh-panel" id="fh-supply-qfilter">' +
      '<div class="fh-panel-head">' +
        '<div>' +
          '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("layers") + ' ' + esc(t("1,215 零件庫採購快篩與品類佔比", "1,215-Part Procurement Filters & Category Share")) + '</h2>' +
          '<p class="fh-panel-sub">' + esc(t("點擊下方篩選快鍵或品類條，直接聯動下方真實 1,215 零件卡片庫；點擊任意卡片開啟多渠道詳情抽屜。", "Click any quick filter or category segment to filter the live 1,215-part catalog below.")) + '</p>' +
        '</div>' +
        '<button type="button" class="fh-btn soft sm" data-fh-focus-parts>' + esc(t("直達零件列表 ↓", "Jump to Parts ↓")) + '</button>' +
      '</div>' +
      '<div class="fh-qfilter-row">' +
        qFilterBtn("all", t("全部零件", "All Parts"), METRICS.total) +
        qFilterBtn("multi", t("多渠道實核", "Multi-Channel"), METRICS.multiCount) +
        qFilterBtn("amz", t("Amazon 已核", "Amazon Priced"), METRICS.amzCount) +
        qFilterBtn("verified", t("淘寶實核", "Taobao Verified"), METRICS.verifiedCount) +
        qFilterBtn("unverified", t("待核實缺口", "Unverified Gaps"), METRICS.unverifiedCount) +
      '</div>' +
      '<div class="fh-cat-bar" role="img" aria-label="' + esc(t("品類分佈條", "Category Distribution")) + '">' +
        topGroups.map(function (g, idx) {
          var pct = (g.count / METRICS.total * 100).toFixed(1);
          return '<div class="fh-cat-seg" data-fh-cat-filter="' + esc(g.group) + '" style="width:' + pct + '%;background:' + catPalette[idx % catPalette.length] + '" title="' + esc(g.group + ": " + g.count + " (" + pct + "%)") + '"></div>';
        }).join("") +
        (otherCount > 0 ? '<div class="fh-cat-seg" data-fh-cat-filter="" style="width:' + (otherCount / METRICS.total * 100).toFixed(1) + '%;background:' + catPalette[6] + '" title="' + esc(t("其他分組", "Other") + ": " + otherCount) + '"></div>' : "") +
      '</div>' +
      '<div class="fh-cat-legend">' +
        topGroups.map(function (g, idx) {
          var pct = (g.count / METRICS.total * 100).toFixed(1);
          return '<button type="button" class="fh-cat-chip" data-fh-cat-filter="' + esc(g.group) + '">' +
            '<span class="fh-cat-dot" style="background:' + catPalette[idx % catPalette.length] + '"></span>' +
            '<span>' + esc(g.group) + '</span>' +
            '<b class="fh-num">' + g.count + '</b><span style="color:var(--muted)">(' + pct + '%)</span></button>';
        }).join("") +
      '</div>' +
    '</section>';
  }

  function qFilterBtn(key, label, count) {
    return '<button type="button" class="fh-qfilter-btn" data-fh-qfilter="' + key + '" aria-pressed="' + (state.activeQFilter === key) + '">' +
      '<span>' + esc(label) + '</span><span class="fh-side-count">' + count + '</span></button>';
  }

  /* ---------- R3: DEV · Engineering Launchpad + 66 3D Wall HTML ---------- */
  function renderDevHtml() {
    return '<div class="fh-dev-launchpad">' +
      '<button type="button" class="fh-portal-card fh-spotlight" data-fh-jump-tab="pipeline">' +
        '<div><span class="fh-badge">' + svgIcon("activity", "fh-svg-sm") + ' ' + METRICS.ideasCount + ' ' + esc(t("創意＋自訂拆解", "Ideas + Decompose")) + '</span>' +
        '<h3 style="margin-top:10px">' + esc(t("AI 硬體創意流水線", "AI Hardware Idea Pipeline")) + '</h3>' +
        '<p>' + esc(t("一句話本地規則或 BYOK AI 拆解需求、火花碰撞器、30 創意庫與 63 開源 DIY 項目，買前先過仿真閘門。", "Decompose requirements locally or via BYOK AI, browse 30 ideas & 63 DIY builds gated by simulation.")) + '</p></div>' +
        '<div class="fh-portal-foot"><span>' + esc(t("聚焦流水線工作區", "Open Pipeline Tab")) + '</span>' + svgIcon("arrowRight", "fh-svg-sm") + '</div>' +
      '</button>' +
      '<button type="button" class="fh-portal-card fh-spotlight" data-fh-jump-tab="pcb">' +
        '<div><span class="fh-badge amber">' + svgIcon("shield", "fh-svg-sm") + ' ' + esc(t("14 問防呆閘門", "14-Q Gate")) + '</span>' +
        '<h3 style="margin-top:10px">' + esc(t("PCB 下單前 14 問檢查卡", "PCB 14-Question Checklist")) + '</h3>' +
        '<p>' + esc(t("逐項覆核電源、復位、天線淨空與引腳封裝，一鍵複製提問給畫板工程師或 Agent。", "Verify power, reset, RF keep-out, and footprints before fab; one-click copy checklist.")) + '</p></div>' +
        '<div class="fh-portal-foot"><span>' + esc(t("開啟 14 問檢查卡", "Open PCB Checklist")) + '</span>' + svgIcon("arrowRight", "fh-svg-sm") + '</div>' +
      '</button>' +
      '<a class="fh-portal-card fh-spotlight" href="lab.html">' +
        '<div><span class="fh-badge blue">' + svgIcon("flask", "fh-svg-sm") + ' ' + esc(t("20 個 3D 實驗", "20 3D Labs")) + '</span>' +
        '<h3 style="margin-top:10px">' + esc(t("動手實驗室 lab.html", "Hands-on Lab (lab.html)")) + '</h3>' +
        '<p>' + esc(t("涵蓋 LED、舵機、超聲波、溫濕度、雷達與繼電器 20 個互動電子實驗，改參數即時看數值與 3D 聯動。", "20 interactive Three.js electronics experiments covering LEDs, servos, radar, relays, and sensors.")) + '</p></div>' +
        '<div class="fh-portal-foot"><span>' + esc(t("進入動手實驗室", "Launch lab.html")) + '</span>' + svgIcon("arrowRight", "fh-svg-sm") + '</div>' +
      '</a>' +
      '<a class="fh-portal-card fh-spotlight" href="esp.html">' +
        '<div><span class="fh-badge">' + svgIcon("book", "fh-svg-sm") + ' ' + esc(t("7 部 19 課", "7 Parts / 19 Lessons")) + '</span>' +
        '<h3 style="margin-top:10px">' + esc(t("ESP 工程課 esp.html", "ESP Engineering Course")) + '</h3>' +
        '<p>' + esc(t("以 ESP32-S3-DevKitC-1 從認板供電到桌面環境小站，八層收斂排障與每課七欄目工程體系。", "Structured ESP32-S3 curriculum from power bring-up to full desktop node with 8-layer troubleshooting.")) + '</p></div>' +
        '<div class="fh-portal-foot"><span>' + esc(t("進入 ESP 工程課", "Launch esp.html")) + '</span>' + svgIcon("arrowRight", "fh-svg-sm") + '</div>' +
      '</a>' +
    '</div>' +

    '<section class="fh-panel" id="fh-dev-3dwall">' +
      '<div class="fh-panel-head">' +
        '<div>' +
          '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("cube") + ' ' + esc(t(METRICS.modelCount + " 件文檔級真 3D 元件速查牆", METRICS.modelCount + " Documented 3D Models Quick Wall")) + '</h2>' +
          '<p class="fh-panel-sub">' + esc(t("點擊「3D 檢視」直接開啟真實 GLB 互動 Modal；點擊「詳情」開啟零件多渠道核價抽屜。另支援直達 Pi 5 / Pico 2 高精度專頁。", "Click 3D View to launch real GLB modals or Details for the part pricing drawer; standalone Pi 5 / Pico 2 board pages included.")) + '</p>' +
        '</div>' +
        '<div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">' +
          '<a class="fh-btn ghost sm" href="assets/kaataa-pi5/index.html" target="_blank" rel="noopener">Pi 5 3D ↗</a>' +
          '<a class="fh-btn ghost sm" href="assets/kaataa-pico2/index.html" target="_blank" rel="noopener">Pico 2 3D ↗</a>' +
          '<input type="search" class="fh-input" id="fhWallSearch" placeholder="' + esc(t("篩選 66 件 3D 元件…", "Filter 66 3D models…")) + '" style="min-height:32px;padding:4px 10px;width:185px">' +
        '</div>' +
      '</div>' +
      '<div class="fh-3d-wall-grid" id="fhWallGrid"></div>' +
    '</section>';
  }

  /* ---------- R4: ADMIN · Telemetry + Real Data Audit + Publish Console ---------- */
  function renderAdminHtml() {
    var pricedPct = (METRICS.pricedCount / METRICS.total * 100).toFixed(1);
    var multiPct = (METRICS.multiOrAmzCount / METRICS.total * 100).toFixed(1);
    var d3Pct = (METRICS.modelCount / METRICS.total * 100).toFixed(1);

    // Build 30-shift status cells (deterministic demo telemetry)
    var shifts = [];
    for (var i = 1; i <= 30; i++) {
      var st = (i === 11 || i === 23) ? "warn" : (i === 19 ? "err" : "ok");
      var oee = st === "err" ? "84.1%" : (st === "warn" ? "89.6%" : (91.5 + (i % 5) * 0.6).toFixed(1) + "%");
      shifts.push({ idx: i, st: st, oee: oee, uph: st === "err" ? 318 : (395 + (i % 7) * 8) });
    }

    return '<div class="fh-admin-grid">' +
      /* Left: 6-Station Telemetry & Work Order Console (Explicit Demo Telemetry) */
      '<section class="fh-panel">' +
        '<div class="fh-panel-head">' +
          '<div>' +
            '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("activity") + ' ' + esc(t("6 工位 OEE / 良率與工單告警台", "6-Station OEE Telemetry & Work Order Console")) + '</h2>' +
            '<p class="fh-panel-sub">' + esc(t("覆蓋 SMT / AOI / DIP / 總裝 / 老化 / AGV 六工位與 30 班次運行軌跡。", "Covers SMT, AOI, DIP, Assembly, Burn-in & AGV across 30 shift windows.")) + '</p>' +
          '</div>' +
          '<span class="fh-badge amber">' + esc(t("示範遙測數據 · Demo Telemetry", "Demo Telemetry")) + '</span>' +
        '</div>' +
        '<div class="fh-gauge-row">' +
          gaugeBox("92.4%", 92.4, t("綜合 OEE", "Overall OEE"), "") +
          gaugeBox("99.3%", 99.3, t("一次良率 FPY", "First-Pass Yield"), "blue") +
          gaugeBox("95.8%", 95.8, t("設備稼動率", "Availability"), "amber") +
        '</div>' +
        '<div class="fh-tracker-wrap">' +
          '<div class="fh-tracker-head"><span>' + esc(t("近 30 班次狀態軌跡（懸停查看）", "Last 30 Shifts Status Tracker (Hover)")) + '</span><span class="fh-mono" id="fhShiftReadout">' + esc(t("班次 #30 · OEE 93.9% · 411 UPH", "Shift #30 · OEE 93.9% · 411 UPH")) + '</span></div>' +
          '<div class="fh-tracker-bars" id="fhShiftTracker">' +
            shifts.map(function (sh) {
              return '<button type="button" class="fh-tracker-cell ' + sh.st + '" data-fh-shift="Shift #' + sh.idx + " · OEE " + sh.oee + " · " + sh.uph + ' UPH" aria-label="Shift ' + sh.idx + ' ' + sh.oee + '"></button>';
            }).join("") +
          '</div>' +
        '</div>' +
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;gap:8px">' +
          '<b style="font-size:13px">' + esc(t("工單與產線告警", "Work Orders & Alerts")) + '</b>' +
          '<div class="fh-style-switcher">' +
            '<button type="button" class="fh-mini-btn" data-fh-alert-filter="all" aria-pressed="true">' + esc(t("全部", "All")) + '</button>' +
            '<button type="button" class="fh-mini-btn" data-fh-alert-filter="warn" aria-pressed="false">' + esc(t("預警", "Warn")) + '</button>' +
          '</div>' +
        '</div>' +
        '<div class="fh-alert-list" id="fhAdminAlerts"></div>' +
      '</section>' +

      /* Right: Real-Time 1,215-Part Master Data Quality Audit */
      '<section class="fh-panel" id="fh-admin-audit">' +
        '<div class="fh-panel-head">' +
          '<div>' +
            '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("shield") + ' ' + esc(t("1,215 零件主數據品質即時稽核", "Live 1,215-Part Master Data Quality Audit")) + '</h2>' +
            '<p class="fh-panel-sub">' + esc(t("100% 即時掃描頁內真實資料集；點擊任意「待核實」缺口項目直接開啟零件詳情抽屜覆核。", "100% live scan of embedded real parts data; click any unverified item to inspect its Part Detail Drawer.")) + '</p>' +
          '</div>' +
          '<span class="fh-badge">' + esc(t("真實實時運算", "Live Real Data")) + '</span>' +
        '</div>' +
        '<div class="fh-audit-kpis">' +
          '<div class="fh-audit-kpi"><b>' + pricedPct + '%</b><span>' + esc(t("已計價 (" + METRICS.pricedCount + "/" + METRICS.total + ")", "Priced (" + METRICS.pricedCount + ")")) + '</span></div>' +
          '<div class="fh-audit-kpi"><b style="color:var(--amber)">' + METRICS.unverifiedCount + '</b><span>' + esc(t("待核實缺口", "Unverified Gaps")) + '</span></div>' +
          '<div class="fh-audit-kpi"><b>' + multiPct + '%</b><span>' + esc(t("多渠道/Amz (" + METRICS.multiOrAmzCount + ")", "Multi/Amz (" + METRICS.multiOrAmzCount + ")")) + '</span></div>' +
          '<div class="fh-audit-kpi"><b>' + d3Pct + '%</b><span>' + esc(t("文檔級 3D (" + METRICS.modelCount + ")", "3D CAD (" + METRICS.modelCount + ")")) + '</span></div>' +
        '</div>' +
        '<div style="font-size:12.5px;font-weight:800;margin-bottom:4px;display:flex;justify-content:space-between;align-items:center">' +
          '<span>' + esc(t("全部 " + METRICS.unverifiedCount + " 項待核實元器件（點擊直開抽屜）", "All " + METRICS.unverifiedCount + " Unverified Parts (Click to Inspect)")) + '</span>' +
          '<span class="fh-code-tag">GAP-' + METRICS.unverifiedCount + '</span>' +
        '</div>' +
        '<div class="fh-unv-list">' +
          METRICS.unverified.map(function (p) {
            return '<button type="button" class="fh-unv-btn" data-fh-open-part="' + esc(p.slug) + '">' +
              '<b>' + esc(p.name) + '</b><span>' + esc((p.group || "") + " · " + (p.category || "")) + '</span></button>';
          }).join("") +
        '</div>' +
      '</section>' +
    '</div>' +

    /* Publish Console: Live Style (G1-G4) & Layout (L1-L3) Switcher + Copy URL */
    '<section class="fh-panel" id="fh-admin-publish">' +
      '<div class="fh-panel-head">' +
        '<div>' +
          '<h2 class="fh-panel-title" style="margin:0">' + svgIcon("sliders") + ' ' + esc(t("顯示風格（G1–G4）與佈局骨架（L1–L3）即時切換發布台", "Live Style (G1–G4) & Layout (L1–L3) Publish Console")) + '</h2>' +
          '<p class="fh-panel-sub">' + esc(t("即時切換正式站視覺流派與佈局骨架，同步生成可分享 URL 與分支預設配置代碼。", "Preview style & layout presets live on the full production site and copy parameterized URLs or branch config.")) + '</p>' +
        '</div>' +
        '<span class="fh-code-tag">PUB-06</span>' +
      '</div>' +
      '<div class="fh-pub-grid">' +
        pubStyleCard("g1", "G1 · Geist / Linear", t("44px 貼邊頂欄、0px 銳利邊角、1px Hairline 網格與 + 十字角標", "44px flush topbar, 0px sharp corners, 1px hairline grids & + crosshairs")) +
        pubStyleCard("g2", "G2 · Magic Bento", t("膠囊頂欄、不對稱便當盒焦點卡、動態 Border Beam 流光與 Spotlight 光斑", "Pill topbar, asymmetric Bento hero, animated Border Beam & Spotlight")) +
        pubStyleCard("g3", "G3 · Tremor SCADA", t("28px 藍圖網格、四角瞄準括號、3.5px 狀態色條、SCADA 時鐘與跑馬燈", "28px blueprint grid, corner brackets, 3.5px status bars, SCADA clock & ticker")) +
        pubStyleCard("g4", "G4 · Glass Spatial", t("柔和多色環境光場、blur(26px) 毛玻璃卡片、大圓角舒展展廳空間", "Soft ambient orbs, blur(26px) frosted glass panels & gallery breathing room")) +
      '</div>' +
      '<div class="fh-pub-grid cols-3">' +
        pubLayoutCard("l1", "L1 · 1080p 指揮艙", t("政府考察大屏駕駛艙，緊湊多欄首屏一覽全局", "Compact 1080p command deck tailored for wall displays")) +
        pubLayoutCard("l2", "L2 · 現代側欄工作台", t("固定 248px 左導航欄＋中央工作區＋右側檢視摘要", "Fixed 248px left sidebar + center workspace + right inspector")) +
        pubLayoutCard("l3", "L3 · 便當盒敘事展廳", t("左黏性章節進度軌＋雙欄海報 Hero＋縱向敘事章節", "Sticky left chapter rail + 2-col poster hero + vertical chapters")) +
      '</div>' +
      '<div class="fh-url-box">' +
        '<code class="fh-url-code" id="fhPubUrl"></code>' +
        '<button type="button" class="fh-btn sm" id="fhCopyUrlBtn">' + svgIcon("copy", "fh-svg-sm") + ' ' + esc(t("一鍵複製參數 URL", "Copy Parameter URL")) + '</button>' +
      '</div>' +
    '</section>';
  }

  function gaugeBox(valStr, pct, label, tone) {
    var r = 18;
    var circ = 2 * Math.PI * r;
    var offset = circ * (1 - Math.min(100, Math.max(0, pct)) / 100);
    return '<div class="fh-gauge-box">' +
      '<svg class="fh-gauge-svg" viewBox="0 0 44 44" aria-hidden="true">' +
        '<circle class="fh-gauge-bg" cx="22" cy="22" r="' + r + '"/>' +
        '<circle class="fh-gauge-fg ' + tone + '" cx="22" cy="22" r="' + r + '" stroke-dasharray="' + circ.toFixed(1) + '" stroke-dashoffset="' + offset.toFixed(1) + '"/>' +
      '</svg>' +
      '<div><div class="fh-gauge-val">' + valStr + '</div><div class="fh-gauge-lab">' + esc(label) + '</div></div>' +
    '</div>';
  }

  function pubStyleCard(id, title, desc) {
    return '<button type="button" class="fh-choice-card" data-fh-set-style="' + id + '" aria-pressed="' + (state.style === id) + '">' +
      '<b>' + esc(title) + '</b><span>' + esc(desc) + '</span></button>';
  }

  function pubLayoutCard(id, title, desc) {
    return '<button type="button" class="fh-choice-card" data-fh-set-layout="' + id + '" aria-pressed="' + (state.layout === id) + '">' +
      '<b>' + esc(title) + '</b><span>' + esc(desc) + '</span></button>';
  }

  /* ---------- Interactive DAG Logic ---------- */
  function computeBalancedDagPositions(wrap) {
    var w = wrap.clientWidth || 640;
    var h = wrap.clientHeight || 292;
    var sampleNode = wrap.querySelector(".fh-dag-node");
    var nw = (sampleNode && sampleNode.offsetWidth) || (w < 520 ? 132 : 158);
    var nh = (sampleNode && sampleNode.offsetHeight) || 78;
    var cols = w < 500 ? 2 : 3;
    var rows = Math.ceil(STATIONS.length / cols);
    var padX = Math.max(16, Math.min(40, Math.round((w - cols * nw) / (cols + 1))));
    var gapX = cols > 1 ? Math.max(12, Math.floor((w - padX * 2 - cols * nw) / (cols - 1))) : 0;
    var padY = Math.max(18, Math.round((h - rows * nh) / (rows + 1)));
    var gapY = rows > 1 ? Math.max(14, Math.floor((h - padY * 2 - rows * nh) / (rows - 1))) : 0;
    STATIONS.forEach(function (st, idx) {
      var col = idx % cols;
      var row = Math.floor(idx / cols);
      state.stationPos[st.id] = {
        x: Math.round(padX + col * (nw + gapX)),
        y: Math.round(padY + row * (nh + gapY))
      };
    });
  }

  function drawDagEdges() {
    var wrap = document.getElementById("fhDagWrap");
    var svg = document.getElementById("fhDagSvg");
    if (!wrap || !svg) return;
    var w = wrap.clientWidth || 640;
    var h = wrap.clientHeight || 292;
    svg.setAttribute("viewBox", "0 0 " + w + " " + h);

    if (!state.dagDragged) {
      computeBalancedDagPositions(wrap);
    }

    // Clamp nodes inside canvas width cleanly
    var nodes = wrap.querySelectorAll(".fh-dag-node");
    var centers = {};
    nodes.forEach(function (node) {
      var id = node.dataset.fhStation;
      var nw = node.offsetWidth || 148;
      var nh = node.offsetHeight || 78;
      var pos = state.stationPos[id] || { x: 20, y: 20 };
      var cx = Math.max(8, Math.min(w - nw - 8, pos.x));
      var cy = Math.max(8, Math.min(h - nh - 8, pos.y));
      node.style.left = cx + "px";
      node.style.top = cy + "px";
      centers[id] = { x: cx + nw / 2, y: cy + nh / 2 };
    });

    var paths = DAG_EDGES.map(function (pair) {
      var a = centers[pair[0]], b = centers[pair[1]];
      if (!a || !b) return "";
      var dx = (b.x - a.x) * 0.45;
      var d = "M " + a.x.toFixed(1) + " " + a.y.toFixed(1) +
        " C " + (a.x + dx).toFixed(1) + " " + a.y.toFixed(1) + ", " +
        (b.x - dx).toFixed(1) + " " + b.y.toFixed(1) + ", " +
        b.x.toFixed(1) + " " + b.y.toFixed(1);
      return '<path class="fh-dag-edge" d="' + d + '"/>' +
        '<path class="fh-dag-edge-flow" d="' + d + '"/>';
    }).join("");
    svg.innerHTML = paths;
  }

  function renderDagDetail() {
    var box = document.getElementById("fhDagDetail");
    if (!box) return;
    var st = STATIONS.find(function (s) { return s.id === state.selectedStation; }) || STATIONS[0];
    var p = PART_BY_SLUG[st.partSlug];
    box.innerHTML =
      '<div class="fh-dag-detail-info">' +
        '<div><span class="fh-code-tag">' + st.id + '</span> <b>' + esc(t(st.zh, st.en)) + '</b> · <span class="fh-mono" style="color:var(--accent)">OEE ' + st.oee + ' · ' + st.uph + ' UPH · ' + esc(t("良率 ", "Yield ")) + st.yield + '</span></div>' +
        '<p>' + esc(t(st.descZh, st.descEn)) + '</p>' +
      '</div>' +
      (p ? '<button type="button" class="fh-btn soft sm" data-fh-open-part="' + esc(p.slug) + '">' + svgIcon("layers", "fh-svg-sm") + ' ' + esc(t("關聯零件：", "Linked Part: ") + p.name) + '</button>' : "");
  }

  function bindDagInteractions() {
    var wrap = document.getElementById("fhDagWrap");
    if (!wrap) return;
    renderDagDetail();

    // Dragging nodes
    var dragging = null;
    wrap.addEventListener("pointerdown", function (e) {
      var node = e.target.closest(".fh-dag-node");
      if (!node) return;
      var id = node.dataset.fhStation;
      state.selectedStation = id;
      wrap.querySelectorAll(".fh-dag-node").forEach(function (n) {
        n.classList.toggle("selected", n.dataset.fhStation === id);
      });
      renderDagDetail();
      updateL2Inspector();

      var rect = node.getBoundingClientRect();
      var wRect = wrap.getBoundingClientRect();
      dragging = {
        node: node,
        id: id,
        offsetX: e.clientX - rect.left,
        offsetY: e.clientY - rect.top,
        wRect: wRect
      };
      try { node.setPointerCapture(e.pointerId); } catch (err) {}
    });

    wrap.addEventListener("pointermove", function (e) {
      if (!dragging) return;
      state.dagDragged = true;
      var nx = e.clientX - dragging.wRect.left - dragging.offsetX;
      var ny = e.clientY - dragging.wRect.top - dragging.offsetY;
      var maxX = wrap.clientWidth - dragging.node.offsetWidth - 8;
      var maxY = wrap.clientHeight - dragging.node.offsetHeight - 8;
      state.stationPos[dragging.id] = {
        x: Math.max(8, Math.min(maxX, Math.round(nx))),
        y: Math.max(8, Math.min(maxY, Math.round(ny)))
      };
      drawDagEdges();
    });

    function stopDrag() { dragging = null; }
    wrap.addEventListener("pointerup", stopDrag);
    wrap.addEventListener("pointercancel", stopDrag);

    var pauseBtn = document.getElementById("fhDagPause");
    if (pauseBtn) {
      pauseBtn.addEventListener("click", function () {
        state.dagPaused = !state.dagPaused;
        wrap.classList.toggle("paused", state.dagPaused);
        pauseBtn.innerHTML = svgIcon(state.dagPaused ? "play" : "pause", "fh-svg-sm") + " " + esc(state.dagPaused ? t("繼續流光", "Resume") : t("暫停流光", "Pause"));
      });
    }

    var resetBtn = document.getElementById("fhDagReset");
    if (resetBtn) {
      resetBtn.addEventListener("click", function () {
        state.dagDragged = false;
        drawDagEdges();
        toast(t("已重置工位節點佈局", "Station layout reset"));
      });
    }

    var stageStrip = document.getElementById("fhStageStrip");
    if (stageStrip) {
      stageStrip.addEventListener("click", function (e) {
        var btn = e.target.closest("[data-fh-stage]");
        if (!btn) return;
        state.selectedStage = Number(btn.dataset.fhStage);
        stageStrip.querySelectorAll(".fh-stage-pill").forEach(function (b, idx) {
          b.classList.toggle("active", idx === state.selectedStage);
        });
        var lit = (PIPELINE_STAGES[state.selectedStage] || {}).stations || [];
        wrap.querySelectorAll(".fh-dag-node").forEach(function (n) {
          n.classList.toggle("stage-lit", lit.indexOf(n.dataset.fhStation) >= 0);
        });
        if (lit[0]) {
          state.selectedStation = lit[0];
          renderDagDetail();
          updateL2Inspector();
        }
      });
    }

    window.addEventListener("resize", drawDagEdges);
  }

  /* ---------- R2: Real BOM Calculator & CSV Export ---------- */
  function computeBomTotals() {
    var low = 0, high = 0, amzLowCny = 0, amzHighCny = 0, amzCount = 0, unverified = [];
    state.bomItems.forEach(function (item) {
      var p = item.slug ? PART_BY_SLUG[item.slug] : PART_BY_NAME[item.name];
      var qty = Math.max(1, Number(item.qty) || 1);
      if (!p || p.priceLow == null) {
        unverified.push({ item: item, part: p });
        return;
      }
      var pLo = p.priceLow;
      var pHi = p.priceHigh != null ? p.priceHigh : pLo;
      low += pLo * qty;
      high += pHi * qty;
      if (p.amazon && p.amazon.usdLow != null) {
        amzCount++;
        var aLo = p.amazon.usdLow * AMZ_RATE;
        var aHi = (p.amazon.usdHigh != null ? p.amazon.usdHigh : p.amazon.usdLow) * AMZ_RATE;
        amzLowCny += aLo * qty;
        amzHighCny += aHi * qty;
      }
    });
    return { low: low, high: high, amzLowCny: amzLowCny, amzHighCny: amzHighCny, amzCount: amzCount, unverified: unverified };
  }

  function renderBomTable() {
    var tiersEl = document.getElementById("fhBomTiers");
    var bodyEl = document.getElementById("fhBomBody");
    var gapEl = document.getElementById("fhBomGapAlert");
    if (!tiersEl || !bodyEl || !gapEl) return;

    var res = computeBomTotals();
    var tiers = [
      { label: t("1 套打樣", "1 Unit Prototype"), mult: 1, factor: 1.0, badge: "1.00×", primary: true },
      { label: t("100 套試產", "100 Units Pilot"), mult: 100, factor: 0.88, badge: t("×0.88 階梯預估", "0.88× Est."), primary: false },
      { label: t("1,000 套量產", "1,000 Units Mass"), mult: 1000, factor: 0.76, badge: t("×0.76 階梯預估", "0.76× Est."), primary: false }
    ];

    tiersEl.innerHTML = tiers.map(function (tr) {
      var lo = res.low * tr.mult * tr.factor;
      var hi = res.high * tr.mult * tr.factor;
      var unitLo = res.low * tr.factor;
      var unitHi = res.high * tr.factor;
      return '<div class="fh-tier-card' + (tr.primary ? " primary" : "") + '">' +
        '<div class="fh-tier-label"><span>' + esc(tr.label) + '</span><span class="fh-code-tag">' + esc(tr.badge) + '</span></div>' +
        '<div class="fh-tier-amount">' + esc(state.bomItems.length ? priceRange(lo, hi) : "¥0") + '</div>' +
        '<div class="fh-tier-sub">' + esc(t("折合單套 ", "Per unit: ") + (state.bomItems.length ? priceRange(unitLo, unitHi) : "¥0")) + '</div>' +
      '</div>';
    }).join("");

    if (!state.bomItems.length) {
      bodyEl.innerHTML = '<tr><td colspan="7" style="text-align:center;color:var(--muted);padding:18px">' + esc(t("清單為空，請選擇預設整機專案或搜尋 1,215 零件加入。", "List is empty. Load a project BOM or search any of 1,215 parts above.")) + '</td></tr>';
    } else {
      bodyEl.innerHTML = state.bomItems.map(function (item, idx) {
        var p = item.slug ? PART_BY_SLUG[item.slug] : PART_BY_NAME[item.name];
        var qty = Math.max(1, Number(item.qty) || 1);
        var unv = !p || p.priceLow == null;
        var unitStr = unv ? t("待核實", "Unverified") : priceRange(p.priceLow, p.priceHigh);
        var amzStr = "—";
        var spreadStr = "—";
        if (p && p.amazon && p.amazon.usdLow != null) {
          var aCny = p.amazon.usdLow * AMZ_RATE;
          amzStr = "$" + p.amazon.usdLow.toFixed(2) + " (≈" + money(aCny) + ")";
          if (!unv && p.priceLow > 0) {
            var diffPct = Math.round(((aCny - p.priceLow) / p.priceLow) * 100);
            spreadStr = (diffPct >= 0 ? "+" : "") + diffPct + "%";
          }
        }
        var sub100 = unv ? t("不計入", "Excluded") : priceRange(p.priceLow * qty * 100 * 0.88, (p.priceHigh != null ? p.priceHigh : p.priceLow) * qty * 100 * 0.88);
        return '<tr class="' + (unv ? "warn-row" : "") + '">' +
          '<td>' + (p ? '<button type="button" class="fh-link-btn" data-fh-open-part="' + esc(p.slug) + '">' + esc(p.name) + '</button>' : esc(item.name)) +
            (unv ? ' <span class="fh-badge amber">' + esc(t("缺口", "Gap")) + '</span>' : "") + '</td>' +
          '<td><input type="number" class="fh-qty-input" min="1" max="9999" value="' + qty + '" data-fh-bom-qty="' + idx + '" aria-label="qty"></td>' +
          '<td class="num">' + esc(unitStr) + '</td>' +
          '<td class="num">' + esc(amzStr) + '</td>' +
          '<td class="num">' + esc(spreadStr) + '</td>' +
          '<td class="num">' + esc(sub100) + '</td>' +
          '<td><button type="button" class="fh-rm-btn" data-fh-bom-rm="' + idx + '" aria-label="' + esc(t("移除", "Remove")) + '">×</button></td>' +
        '</tr>';
      }).join("");
    }

    if (res.unverified.length) {
      gapEl.innerHTML = '<div class="fh-gap-alert">' +
        '<div>' + svgIcon("alert", "fh-svg-sm") + ' <b>' + esc(t("待核實價格缺口告警：", "Unverified Pricing Gap Alert: ")) + '</b>' +
        esc(t("共 " + res.unverified.length + " 項零件查無實價，已排除於合計之外（嚴格不編價）：", res.unverified.length + " item(s) lack verified pricing and are excluded from totals: ")) +
        res.unverified.map(function (u) {
          return u.part ? '<button type="button" class="fh-link-btn" data-fh-open-part="' + esc(u.part.slug) + '">' + esc(u.part.name) + '</button>' : esc(u.item.name);
        }).join("、") +
        '</div></div>';
    } else {
      gapEl.innerHTML = "";
    }
    updateL2Inspector();
  }

  function buildBomCsv() {
    var cols = ["Part Name", "Slug", "Category", "Qty", "CNY Low", "CNY High", "Amazon USD Low", "Amazon CNY Equiv (7.15)", "1-Unit CNY Low", "100-Unit Est (0.88x) Low", "1000-Unit Est (0.76x) Low", "Price Status", "Source URL"];
    function csvCell(v) {
      var s = String(v == null ? "" : v);
      return /[",\n\r]/.test(s) ? '"' + s.replace(/"/g, '""') + '"' : s;
    }
    var lines = [cols.map(csvCell).join(",")];
    state.bomItems.forEach(function (item) {
      var p = item.slug ? PART_BY_SLUG[item.slug] : PART_BY_NAME[item.name];
      var qty = Math.max(1, Number(item.qty) || 1);
      var lo = p && p.priceLow != null ? p.priceLow : "";
      var hi = p && p.priceHigh != null ? p.priceHigh : lo;
      var amzUsd = p && p.amazon && p.amazon.usdLow != null ? p.amazon.usdLow.toFixed(2) : "";
      var amzCny = p && p.amazon && p.amazon.usdLow != null ? (p.amazon.usdLow * AMZ_RATE).toFixed(2) : "";
      lines.push([
        p ? p.name : item.name,
        p ? p.slug : "",
        p ? p.category : "",
        qty,
        lo,
        hi,
        amzUsd,
        amzCny,
        lo !== "" ? (lo * qty).toFixed(2) : "UNVERIFIED",
        lo !== "" ? (lo * qty * 100 * 0.88).toFixed(2) : "UNVERIFIED",
        lo !== "" ? (lo * qty * 1000 * 0.76).toFixed(2) : "UNVERIFIED",
        p ? (p.kindLabel || (lo === "" ? "待核實" : "公開參考價")) : "待核實",
        p ? (p.sourceUrl || "") : ""
      ].map(csvCell).join(","));
    });
    return "\uFEFF" + lines.join("\r\n");
  }

  function exportBomCsv() {
    var csv = buildBomCsv();
    window.FABHARBOR_LAST_CSV = csv;
    try {
      var blob = new Blob([csv], { type: "text/csv;charset=utf-8;" });
      var url = URL.createObjectURL(blob);
      var a = document.createElement("a");
      a.href = url;
      a.download = "fabharbor-bom-quote-" + new Date().toISOString().slice(0, 10) + ".csv";
      document.body.appendChild(a);
      a.click();
      setTimeout(function () { a.remove(); URL.revokeObjectURL(url); }, 300);
    } catch (e) {}
    toast(t("已匯出 CSV 報價單（共 " + state.bomItems.length + " 項）", "Exported CSV quote (" + state.bomItems.length + " items)"));
    return csv;
  }

  /* ---------- R3: 66 Documented 3D Models Wall ---------- */
  function render3dWall() {
    var grid = document.getElementById("fhWallGrid");
    if (!grid) return;
    var q = toSimp(state.wallQuery || "").toLowerCase().trim();
    var list = METRICS.modelSlugs.map(function (slug) {
      return { slug: slug, model: MODELS[slug], part: PART_BY_SLUG[slug] };
    }).filter(function (row) {
      if (!row.model) return false;
      if (!q) return true;
      var name = row.part ? row.part.name : (row.slug === "xiaozhi-assembly" ? "小智 AI 整機拼裝 3D" : (row.model.board || row.slug));
      var hay = toSimp(name + " " + (row.part ? (row.part.category + " " + row.part.group) : (row.model.docBasis || "整機拼裝")) + " " + row.slug + " " + (row.model.board || "")).toLowerCase();
      return hay.indexOf(q) >= 0;
    });

    grid.innerHTML = list.map(function (row) {
      var p = row.part, m = row.model;
      var dims = m.dimsMm ? (m.dimsMm[1] + "×" + m.dimsMm[0] + "mm") : "3D GLB";
      var displayName = p ? p.name : (row.slug === "xiaozhi-assembly" ? t("小智 AI 整機拼裝 3D", "Xiaozhi AI Assembly 3D") : (m.board || row.slug));
      var metaText = p ? (dims + " · " + priceRange(p.priceLow, p.priceHigh)) : (dims + " · " + t("整機拼裝 GLB", "Full Assembly GLB"));
      var imgHtml = (p && p.image) ? '<img src="' + esc(p.image) + '" alt="' + esc(displayName) + '" loading="lazy">' : svgIcon("cube", "fh-svg-lg");
      var secondBtn = p
        ? '<button type="button" class="fh-btn ghost sm" data-fh-open-part="' + esc(p.slug) + '">' + esc(t("詳情", "Detail")) + '</button>'
        : '<button type="button" class="fh-btn ghost sm" data-fh-open-example="2">' + esc(t("整機 BOM", "Build BOM")) + '</button>';
      return '<article class="fh-3d-tile">' +
        '<div class="fh-3d-tile-img">' + imgHtml + '</div>' +
        '<div class="fh-3d-tile-name" title="' + esc(displayName) + '">' + esc(displayName) + '</div>' +
        '<div class="fh-3d-tile-meta">' + esc(metaText) + '</div>' +
        '<div class="fh-3d-tile-actions">' +
          '<button type="button" class="fh-btn sm" data-model3d="' + esc(row.slug) + '" data-model3d-name="' + esc(displayName) + '" data-model3d-img="' + esc((p && p.image) || "") + '">' + esc(t("3D 檢視", "3D View")) + '</button>' +
          secondBtn +
        '</div>' +
      '</article>';
    }).join("");
  }

  /* ---------- R4: Admin Alerts & Publish Console ---------- */
  function renderAdminAlerts() {
    var box = document.getElementById("fhAdminAlerts");
    if (!box) return;
    var items = ALERTS_DATA.filter(function (a) {
      return state.alertFilter === "all" || a.level === state.alertFilter;
    });
    box.innerHTML = items.map(function (a) {
      return '<div class="fh-alert-item' + (a.ack ? " ack" : "") + '">' +
        '<div><span class="fh-badge ' + (a.level === "warn" ? "amber" : "blue") + '">' + a.id + '</span> ' +
        '<span class="fh-code-tag">' + a.station + '</span> ' +
        '<span>' + esc(t(a.zh, a.en)) + '</span></div>' +
        '<button type="button" class="fh-btn ghost sm" data-fh-ack="' + a.id + '">' + esc(a.ack ? t("已確認", "Acked") : t("確認", "Ack")) + '</button>' +
      '</div>';
    }).join("");
  }

  function updatePublishConsole() {
    var code = document.getElementById("fhPubUrl");
    if (!code) return;
    var base = window.location.origin === "null" ? "index.html" : (window.location.origin + window.location.pathname);
    code.textContent = base + "?style=" + state.style + "&layout=" + state.layout + "&role=" + state.role;
  }

  function updateRolePanels() {
    document.querySelectorAll("[data-fh-role-panel]").forEach(function (el) {
      el.hidden = el.dataset.fhRolePanel !== state.role;
    });
    if (state.role === "gov") requestAnimationFrame(drawDagEdges);
  }

  function updateSwitchersUI() {
    document.querySelectorAll("[data-fh-set-role]").forEach(function (b) {
      var on = b.dataset.fhSetRole === state.role;
      if (b.getAttribute("role") === "tab") b.setAttribute("aria-selected", String(on));
      if (b.classList.contains("fh-side-item")) {
        b.classList.toggle("active", on);
        b.setAttribute("aria-current", String(on));
      }
    });
    document.querySelectorAll("[data-fh-set-style]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.fhSetStyle === state.style));
    });
    document.querySelectorAll("[data-fh-set-layout]").forEach(function (b) {
      b.setAttribute("aria-pressed", String(b.dataset.fhSetLayout === state.layout));
    });
    var pillTxt = document.getElementById("fhTopbarPresetTxt");
    if (pillTxt) pillTxt.textContent = state.style.toUpperCase() + " · " + state.layout.toUpperCase();
  }

  /* ---------- 5-Min 9-Stop Bilingual Tour Island + Kiosk Mode ---------- */
  function mountTourIsland() {
    var island = document.createElement("aside");
    island.className = "fh-tour-island minimized";
    island.id = "fh-tour-island";
    island.setAttribute("aria-label", t("5 分鐘政府參觀導覽島", "5-Min Government Guided Tour"));
    document.body.appendChild(island);
    renderTourIsland();
  }

  function formatTimer(sec) {
    var m = Math.floor(sec / 60);
    var s = sec % 60;
    return (m < 10 ? "0" : "") + m + ":" + (s < 10 ? "0" : "") + s;
  }

  function renderTourIsland() {
    var el = document.getElementById("fh-tour-island");
    if (!el) return;
    el.classList.toggle("minimized", state.tourMinimized);
    var stop = TOUR_STOPS[state.tourStop] || TOUR_STOPS[0];
    el.innerHTML =
      '<div class="fh-tour-top">' +
        '<div class="fh-tour-left">' +
          '<span class="fh-tour-timer fh-num">' + formatTimer(state.tourRemain) + '</span>' +
          '<b style="font-size:12.5px">' + esc(state.tourMinimized ? t("5 分鐘政府參觀導覽 (9 站)", "5-Min Guided Tour (9 Stops)") : t(stop.zhTitle, stop.enTitle)) + '</b>' +
        '</div>' +
        '<div class="fh-tour-controls">' +
          '<button type="button" class="fh-tour-btn primary" data-fh-tour-act="toggle">' +
            svgIcon(state.tourPlaying ? "pause" : "play", "fh-svg-sm") + ' ' +
            esc(state.tourPlaying ? t("暫停", "Pause") : (state.tourMinimized ? t("展開導覽", "Start Tour") : t("播放", "Play"))) +
          '</button>' +
          '<button type="button" class="fh-tour-btn" data-fh-tour-act="prev" aria-label="' + esc(t("上一站", "Prev")) + '">' + svgIcon("chevLeft", "fh-svg-sm") + '</button>' +
          '<button type="button" class="fh-tour-btn" data-fh-tour-act="next" aria-label="' + esc(t("下一站", "Next")) + '">' + svgIcon("chevRight", "fh-svg-sm") + '</button>' +
          '<button type="button" class="fh-tour-btn" data-fh-tour-act="kiosk">' + svgIcon("maximize", "fh-svg-sm") + ' ' + esc(state.kiosk ? t("退出 Kiosk", "Exit Kiosk") : "Kiosk") + '</button>' +
          (!state.tourMinimized ? '<button type="button" class="fh-tour-btn" data-fh-tour-act="min" aria-label="' + esc(t("收起導覽島", "Minimize")) + '">' + svgIcon("x", "fh-svg-sm") + '</button>' : "") +
        '</div>' +
      '</div>' +
      '<div class="fh-tour-body">' + esc(t(stop.zhText, stop.enText)) + '</div>' +
      '<div class="fh-tour-stops">' +
        TOUR_STOPS.map(function (st, idx) {
          return '<button type="button" class="fh-stop-pill' + (idx === state.tourStop ? " active" : "") + '" data-fh-tour-stop="' + idx + '">' + (idx + 1) + '</button>';
        }).join("") +
      '</div>';
  }

  var prevTourHighlight = null;
  function goToTourStop(idx, scroll) {
    state.tourStop = (idx + TOUR_STOPS.length) % TOUR_STOPS.length;
    var stop = TOUR_STOPS[state.tourStop];
    if (stop.role && state.role !== stop.role) setRole(stop.role, false);
    if (stop.tab && typeof window.__ohbShowTab === "function") window.__ohbShowTab(stop.tab, false);
    renderTourIsland();

    if (prevTourHighlight) {
      prevTourHighlight.classList.remove("fh-tour-highlight");
      prevTourHighlight = null;
    }
    if (scroll !== false) {
      setTimeout(function () {
        var target = document.querySelector(stop.target);
        if (target) {
          target.classList.add("fh-tour-highlight");
          prevTourHighlight = target;
          target.scrollIntoView({ behavior: "smooth", block: "center" });
        }
      }, 80);
    }
  }

  function startTour() {
    state.tourMinimized = false;
    state.tourPlaying = true;
    goToTourStop(state.tourStop, true);
    clearInterval(state.tourTimer);
    var stopElapsed = 0;
    state.tourTimer = setInterval(function () {
      if (!state.tourPlaying) return;
      state.tourRemain = Math.max(0, state.tourRemain - 1);
      stopElapsed++;
      var curStop = TOUR_STOPS[state.tourStop];
      if (stopElapsed >= (curStop ? curStop.sec : 30)) {
        stopElapsed = 0;
        if (state.tourStop < TOUR_STOPS.length - 1) goToTourStop(state.tourStop + 1, true);
        else { stopTour(); toast(t("5 分鐘參觀導覽已完成", "5-Min guided tour complete")); return; }
      }
      var timerEl = document.querySelector(".fh-tour-timer");
      if (timerEl) timerEl.textContent = formatTimer(state.tourRemain);
    }, 1000);
  }

  function stopTour() {
    state.tourPlaying = false;
    clearInterval(state.tourTimer);
    state.tourTimer = null;
    renderTourIsland();
  }

  function toggleKiosk() {
    state.kiosk = !state.kiosk;
    document.documentElement.dataset.fhKiosk = state.kiosk ? "1" : "0";
    try {
      if (state.kiosk && document.documentElement.requestFullscreen && !document.fullscreenElement) {
        document.documentElement.requestFullscreen().catch(function () {});
      } else if (!state.kiosk && document.fullscreenElement && document.exitFullscreen) {
        document.exitFullscreen().catch(function () {});
      }
    } catch (e) {}
    renderTourIsland();
    toast(state.kiosk ? t("已進入 Kiosk 展示模式", "Kiosk display mode enabled") : t("已退出 Kiosk 模式", "Exited Kiosk mode"));
  }

  /* ---------- Global ⌘K / Ctrl+K Command Palette (Full 1,215 Parts T2S) ---------- */
  function mountCmdPalette() {
    var ov = document.createElement("div");
    ov.className = "fh-cmd-overlay";
    ov.id = "fh-cmd-overlay";
    ov.hidden = true;
    ov.setAttribute("role", "dialog");
    ov.setAttribute("aria-modal", "true");
    ov.setAttribute("aria-label", t("全局命令與 1,215 零件搜尋", "Global Command & 1,215-Part Search"));
    ov.innerHTML =
      '<div class="fh-cmd-box">' +
        '<div class="fh-cmd-head">' +
          svgIcon("search") +
          '<input type="search" id="fhCmdInput" autocomplete="off" placeholder="' + esc(t("搜尋 1,215 零件（支援繁簡／英文）、整機、創意、工位或指令…", "Search 1,215 parts, builds, ideas, stations, or commands…")) + '">' +
          '<kbd class="fh-kbd">ESC</kbd>' +
        '</div>' +
        '<div class="fh-cmd-list" id="fhCmdList" role="listbox"></div>' +
        '<div class="fh-cmd-foot">' +
          '<span id="fhCmdCount">' + esc(t("共索引 " + METRICS.total + " 項真實零件", "Indexed " + METRICS.total + " real parts")) + '</span>' +
          '<span>↑↓ ' + esc(t("選擇", "Navigate")) + ' · ↵ ' + esc(t("開啟", "Open")) + ' · ESC ' + esc(t("關閉", "Close")) + '</span>' +
        '</div>' +
      '</div>';
    document.body.appendChild(ov);

    ov.addEventListener("click", function (e) {
      if (e.target === ov) closeCmd();
      var item = e.target.closest("[data-fh-cmd-idx]");
      if (item) runCmdResult(Number(item.dataset.fhCmdIdx));
    });

    var inp = document.getElementById("fhCmdInput");
    inp.addEventListener("input", function () {
      state.cmdIndex = 0;
      renderCmdResults(inp.value);
    });
    inp.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        if (state.cmdResults.length) {
          state.cmdIndex = (state.cmdIndex + 1) % state.cmdResults.length;
          highlightCmdActive();
        }
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (state.cmdResults.length) {
          state.cmdIndex = (state.cmdIndex - 1 + state.cmdResults.length) % state.cmdResults.length;
          highlightCmdActive();
        }
      } else if (e.key === "Enter") {
        e.preventDefault();
        runCmdResult(state.cmdIndex);
      } else if (e.key === "Escape") {
        e.preventDefault();
        closeCmd();
      }
    });
  }

  function openCmd() {
    var ov = document.getElementById("fh-cmd-overlay");
    var inp = document.getElementById("fhCmdInput");
    if (!ov || !inp) return;
    state.cmdOpen = true;
    state.cmdIndex = 0;
    ov.hidden = false;
    inp.value = "";
    renderCmdResults("");
    requestAnimationFrame(function () { inp.focus(); });
  }

  function closeCmd() {
    var ov = document.getElementById("fh-cmd-overlay");
    if (!ov) return;
    state.cmdOpen = false;
    ov.hidden = true;
  }

  function renderCmdResults(rawQ) {
    var listEl = document.getElementById("fhCmdList");
    var countEl = document.getElementById("fhCmdCount");
    if (!listEl) return;

    var q = toSimp(rawQ || "").toLowerCase().trim();
    var tokens = q.split(/\s+/).filter(Boolean);
    var matchText = function (txt) {
      if (!tokens.length) return true;
      var s = toSimp(txt).toLowerCase();
      return tokens.every(function (tk) { return s.indexOf(tk) >= 0; });
    };

    var groups = [];
    var flat = [];

    // 1. Real 1,215 Parts (Priority when searching!)
    var partHits = tokens.length
      ? PARTS.filter(function (p) { return matchText(p.name + " " + p.spec + " " + p.category + " " + p.group + " " + p.slug); })
      : PARTS.slice(0, 6);
    var shownParts = partHits.slice(0, tokens.length ? 16 : 5);
    if (shownParts.length) {
      groups.push({
        title: t("真實元器件（命中 " + partHits.length + " / " + METRICS.total + "）", "Real Parts (" + partHits.length + " / " + METRICS.total + ")"),
        items: shownParts.map(function (p) {
          return {
            title: p.name,
            sub: (p.group || "") + " · " + (p.spec || ""),
            right: (MODELS[p.slug] ? "3D · " : "") + priceRange(p.priceLow, p.priceHigh),
            run: function () {
              if (typeof window.OHBOpenPart === "function") window.OHBOpenPart(p.slug);
            }
          };
        })
      });
    }

    // 2. Full-build Examples & 30 Ideas
    var buildHits = [];
    EXAMPLES.forEach(function (ex, idx) {
      if (matchText(ex.title + " " + (ex.note || ""))) {
        buildHits.push({
          title: t("整機：", "Build: ") + ex.title,
          sub: (ex.bom || []).length + " " + t("項零件", "parts"),
          right: "BOM",
          run: function () {
            if (typeof BRIDGE.openExample === "function") BRIDGE.openExample(idx);
          }
        });
      }
    });
    IDEAS.forEach(function (idea) {
      if (matchText(idea.title + " " + (idea.pitch || "") + " " + (idea.platform || ""))) {
        buildHits.push({
          title: t("創意：", "Idea: ") + idea.title,
          sub: idea.pitch || idea.platform || "",
          right: "IDEA",
          run: function () {
            if (typeof BRIDGE.openIdea === "function") BRIDGE.openIdea(idea.id);
          }
        });
      }
    });
    if (buildHits.length) {
      groups.push({
        title: t("整機專案與創意庫", "Projects & Ideas"),
        items: buildHits.slice(0, tokens.length ? 8 : 3)
      });
    }

    // 3. 6 Workshop Stations
    var stHits = STATIONS.filter(function (s) { return matchText(s.id + " " + s.zh + " " + s.en); });
    if (stHits.length) {
      groups.push({
        title: t("智慧工廠工位", "Factory Stations"),
        items: stHits.slice(0, 6).map(function (s) {
          return {
            title: s.id + " · " + t(s.zh, s.en),
            sub: "OEE " + s.oee + " · " + s.uph + " UPH",
            right: "DAG",
            run: function () {
              setRole("gov");
              state.selectedStation = s.id;
              renderDagDetail();
              var dag = document.getElementById("fh-gov-dag");
              if (dag) dag.scrollIntoView({ behavior: "smooth", block: "center" });
            }
          };
        })
      });
    }

    // 4. Pages & Commands (Roles, Styles, Layouts, Theme, Language, Lab, ESP)
    var cmds = [
      { title: t("進入動手實驗室 (lab.html · 20 實驗)", "Open Hands-on Lab (lab.html · 20 Labs)"), sub: "lab.html", right: "PAGE", run: function () { window.location.href = "lab.html"; } },
      { title: t("進入 ESP 工程課 (esp.html · 7 部 19 課)", "Open ESP Course (esp.html · 7 Parts / 19)"), sub: "esp.html", right: "PAGE", run: function () { window.location.href = "esp.html"; } },
      { title: t("切換角色：R1 對外參觀展示 (gov)", "Switch Role: R1 Gov Showcase"), sub: "role=gov", right: "ROLE", run: function () { setRole("gov"); } },
      { title: t("切換角色：R2 供應鏈與採購 (supply)", "Switch Role: R2 Supply & BOM"), sub: "role=supply", right: "ROLE", run: function () { setRole("supply"); } },
      { title: t("切換角色：R3 開發者與工程 (dev)", "Switch Role: R3 Developer & CAD"), sub: "role=dev", right: "ROLE", run: function () { setRole("dev"); } },
      { title: t("切換角色：R4 後台營運管理 (admin)", "Switch Role: R4 Ops & Admin"), sub: "role=admin", right: "ROLE", run: function () { setRole("admin"); } },
      { title: t("切換風格：G1 Geist / Linear 極簡線框", "Style: G1 Geist / Linear"), sub: "style=g1", right: "G1", run: function () { setStyle("g1"); } },
      { title: t("切換風格：G2 Magic Bento 便當盒流光", "Style: G2 Magic Bento"), sub: "style=g2", right: "G2", run: function () { setStyle("g2"); } },
      { title: t("切換風格：G3 Tremor / Grafana 工業遙測", "Style: G3 Tremor SCADA"), sub: "style=g3", right: "G3", run: function () { setStyle("g3"); } },
      { title: t("切換風格：G4 Glass Spatial 毛玻璃展廳", "Style: G4 Glass Spatial"), sub: "style=g4", right: "G4", run: function () { setStyle("g4"); } },
      { title: t("切換佈局：L1 1080p 大屏指揮艙", "Layout: L1 Command Deck"), sub: "layout=l1", right: "L1", run: function () { setLayout("l1"); } },
      { title: t("切換佈局：L2 現代側欄工作台", "Layout: L2 Sidebar Workbench"), sub: "layout=l2", right: "L2", run: function () { setLayout("l2"); } },
      { title: t("切換佈局：L3 便當盒敘事展廳", "Layout: L3 Editorial Showcase"), sub: "layout=l3", right: "L3", run: function () { setLayout("l3"); } },
      { title: t("主題：淺色 / Light Theme", "Theme: Light"), sub: "theme=light", right: "THEME", run: function () { if (BRIDGE.applyTheme) BRIDGE.applyTheme("light"); } },
      { title: t("主題：深色 / Dark Theme", "Theme: Dark"), sub: "theme=dark", right: "THEME", run: function () { if (BRIDGE.applyTheme) BRIDGE.applyTheme("dark"); } },
      { title: t("主題：跟隨系統 / System Theme", "Theme: System"), sub: "theme=system", right: "THEME", run: function () { if (BRIDGE.applyTheme) BRIDGE.applyTheme("system"); } },
      { title: t("啟動 5 分鐘政府參觀自動導覽", "Start 5-Min Guided Tour"), sub: "9 stops · 300s", right: "TOUR", run: function () { startTour(); } }
    ].filter(function (c) { return matchText(c.title + " " + c.sub + " " + c.right); });

    if (cmds.length) {
      groups.push({ title: t("系統頁面與快捷指令", "Pages & Commands"), items: cmds.slice(0, tokens.length ? 8 : 6) });
    }

    var html = groups.map(function (g) {
      return '<div class="fh-cmd-group">' + esc(g.title) + '</div>' +
        g.items.map(function (it) {
          var idx = flat.length;
          flat.push(it);
          return '<button type="button" class="fh-cmd-item' + (idx === state.cmdIndex ? " active" : "") + '" role="option" data-fh-cmd-idx="' + idx + '">' +
            '<div class="fh-cmd-item-main"><div class="fh-cmd-item-title">' + esc(it.title) + '</div><div class="fh-cmd-item-sub">' + esc(it.sub) + '</div></div>' +
            '<span class="fh-cmd-item-right">' + esc(it.right) + '</span></button>';
        }).join("");
    }).join("");

    state.cmdResults = flat;
    listEl.innerHTML = html || '<div style="padding:24px;text-align:center;color:var(--muted)">' + esc(t("沒有符合的零件或指令", "No matching parts or commands")) + '</div>';
    if (countEl) {
      countEl.textContent = tokens.length
        ? t("零件命中 " + partHits.length + " 項 · 共顯示 " + flat.length + " 條結果", partHits.length + " parts matched · showing " + flat.length)
        : t("已索引全部 " + METRICS.total + " 項真實零件（支援繁簡互通）", "Indexed all " + METRICS.total + " real parts");
    }
  }

  function highlightCmdActive() {
    var listEl = document.getElementById("fhCmdList");
    if (!listEl) return;
    listEl.querySelectorAll(".fh-cmd-item").forEach(function (el) {
      var on = Number(el.dataset.fhCmdIdx) === state.cmdIndex;
      el.classList.toggle("active", on);
      if (on) el.scrollIntoView({ block: "nearest" });
    });
  }

  function runCmdResult(idx) {
    var item = state.cmdResults[idx];
    if (!item) return;
    closeCmd();
    item.run();
  }

  /* ---------- Global Delegated Event Wiring ---------- */
  function bindGlobalEvents(root) {
    // Spotlight pointer tracking
    var reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (!reducedMotion) {
      document.addEventListener("pointermove", function (e) {
        if (document.documentElement.dataset.fhNoanim === "1") return;
        var card = e.target.closest && e.target.closest(".fh-spotlight");
        if (!card) return;
        var r = card.getBoundingClientRect();
        card.style.setProperty("--mx", (e.clientX - r.left).toFixed(1) + "px");
        card.style.setProperty("--my", (e.clientY - r.top).toFixed(1) + "px");
      }, { passive: true });
    }

    // Global ⌘K / Ctrl+K shortcut
    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (state.cmdOpen) closeCmd(); else openCmd();
      }
    });

    // Click delegation across cockpit, sidebar, inspector, tour island
    document.addEventListener("click", function (e) {
      var tEl = e.target;

      var roleBtn = tEl.closest("[data-fh-set-role]");
      if (roleBtn) { setRole(roleBtn.dataset.fhSetRole); return; }

      var styleBtn = tEl.closest("[data-fh-set-style]");
      if (styleBtn) { setStyle(styleBtn.dataset.fhSetStyle); return; }

      var layoutBtn = tEl.closest("[data-fh-set-layout]");
      if (layoutBtn) { setLayout(layoutBtn.dataset.fhSetLayout); return; }

      var openCmdBtn = tEl.closest("[data-fh-open-cmd]");
      if (openCmdBtn) { openCmd(); return; }

      var startTourBtn = tEl.closest("[data-fh-start-tour]");
      if (startTourBtn) { startTour(); return; }

      var openPartBtn = tEl.closest("[data-fh-open-part]");
      if (openPartBtn) {
        if (typeof window.OHBOpenPart === "function") window.OHBOpenPart(openPartBtn.dataset.fhOpenPart, openPartBtn);
        return;
      }

      var openExBtn = tEl.closest("[data-fh-open-example]");
      if (openExBtn) {
        if (typeof BRIDGE.openExample === "function") BRIDGE.openExample(Number(openExBtn.dataset.fhOpenExample) || 0);
        return;
      }

      var jumpTabBtn = tEl.closest("[data-fh-jump-tab]");
      if (jumpTabBtn) {
        if (typeof window.__ohbShowTab === "function") window.__ohbShowTab(jumpTabBtn.dataset.fhJumpTab, true);
        return;
      }

      var focusPartsBtn = tEl.closest("[data-fh-focus-parts]");
      if (focusPartsBtn) {
        if (typeof window.__ohbShowTab === "function") window.__ohbShowTab("bom", false);
        var pt = document.getElementById("parts-sec-title");
        if (pt) pt.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }

      var csvBtn = tEl.closest("[data-fh-export-csv]");
      if (csvBtn) { exportBomCsv(); return; }

      var bomRm = tEl.closest("[data-fh-bom-rm]");
      if (bomRm) {
        state.bomItems.splice(Number(bomRm.dataset.fhBomRm), 1);
        renderBomTable();
        return;
      }

      var addOpt = tEl.closest("[data-fh-add-slug]");
      if (addOpt) {
        var slug = addOpt.dataset.fhAddSlug;
        var p = PART_BY_SLUG[slug];
        if (p) {
          var existing = state.bomItems.find(function (x) { return x.slug === slug; });
          if (existing) existing.qty++;
          else state.bomItems.push({ slug: p.slug, name: p.name, qty: 1, optional: false });
          state.bomSourceTitle = t("自訂混合清單", "Custom Mix");
          renderBomTable();
          var drop = document.getElementById("fhBomAddDrop");
          var inp = document.getElementById("fhBomAddSearch");
          if (drop) drop.hidden = true;
          if (inp) inp.value = "";
          toast(t("已加入試算單：" + p.name, "Added to BOM: " + p.name));
        }
        return;
      }

      var qfBtn = tEl.closest("[data-fh-qfilter]");
      if (qfBtn) {
        state.activeQFilter = qfBtn.dataset.fhQfilter;
        document.querySelectorAll("[data-fh-qfilter]").forEach(function (b) {
          b.setAttribute("aria-pressed", String(b.dataset.fhQfilter === state.activeQFilter));
        });
        if (typeof window.__ohbShowTab === "function") window.__ohbShowTab("bom", false);
        if (typeof BRIDGE.setPartsFilter === "function") {
          var map = {
            all: { group: "", verOnly: false, pricedOnly: false, customFilter: "" },
            multi: { group: "", verOnly: false, pricedOnly: false, customFilter: "multi" },
            amz: { group: "", verOnly: false, pricedOnly: false, customFilter: "amz" },
            verified: { group: "", verOnly: true, pricedOnly: false, customFilter: "" },
            unverified: { group: "", verOnly: false, pricedOnly: false, customFilter: "unverified" }
          };
          BRIDGE.setPartsFilter(map[state.activeQFilter] || map.all);
        }
        toast(t("已套用採購篩選：" + qfBtn.textContent.trim(), "Applied filter: " + qfBtn.textContent.trim()));
        return;
      }

      var catBtn = tEl.closest("[data-fh-cat-filter]");
      if (catBtn) {
        var grp = catBtn.dataset.fhCatFilter;
        if (typeof window.__ohbShowTab === "function") window.__ohbShowTab("bom", false);
        if (typeof BRIDGE.setPartsFilter === "function") {
          BRIDGE.setPartsFilter({ group: grp, verOnly: false, pricedOnly: false, customFilter: "" });
        }
        var pt2 = document.getElementById("parts-sec-title");
        if (pt2) pt2.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }

      var alertFilter = tEl.closest("[data-fh-alert-filter]");
      if (alertFilter) {
        state.alertFilter = alertFilter.dataset.fhAlertFilter;
        document.querySelectorAll("[data-fh-alert-filter]").forEach(function (b) {
          b.setAttribute("aria-pressed", String(b.dataset.fhAlertFilter === state.alertFilter));
        });
        renderAdminAlerts();
        return;
      }

      var ackBtn = tEl.closest("[data-fh-ack]");
      if (ackBtn) {
        var al = ALERTS_DATA.find(function (x) { return x.id === ackBtn.dataset.fhAck; });
        if (al) { al.ack = !al.ack; renderAdminAlerts(); }
        return;
      }

      var copyUrl = tEl.closest("#fhCopyUrlBtn");
      if (copyUrl) {
        var code = document.getElementById("fhPubUrl");
        if (code && navigator.clipboard) {
          navigator.clipboard.writeText(code.textContent).catch(function () {});
        }
        toast(t("已複製帶參數連結 ✓", "Copied parameterized URL ✓"));
        return;
      }

      var chapterBtn = tEl.closest("[data-fh-chapter]");
      if (chapterBtn) {
        document.querySelectorAll(".fh-chapter-link").forEach(function (b) { b.classList.remove("active"); });
        chapterBtn.classList.add("active");
        if (chapterBtn.dataset.fhChapterTab && typeof window.__ohbShowTab === "function") {
          window.__ohbShowTab(chapterBtn.dataset.fhChapterTab, false);
        }
        var dest = document.querySelector(chapterBtn.dataset.fhChapter);
        if (dest) dest.scrollIntoView({ behavior: "smooth", block: "start" });
        return;
      }

      // Tour Island controls
      var tourAct = tEl.closest("[data-fh-tour-act]");
      if (tourAct) {
        var act = tourAct.dataset.fhTourAct;
        if (act === "toggle") {
          if (state.tourPlaying) stopTour(); else startTour();
        } else if (act === "prev") {
          state.tourMinimized = false;
          goToTourStop(state.tourStop - 1, true);
        } else if (act === "next") {
          state.tourMinimized = false;
          goToTourStop(state.tourStop + 1, true);
        } else if (act === "kiosk") {
          toggleKiosk();
        } else if (act === "min") {
          stopTour();
          state.tourMinimized = true;
          if (prevTourHighlight) { prevTourHighlight.classList.remove("fh-tour-highlight"); prevTourHighlight = null; }
          renderTourIsland();
        }
        return;
      }

      var tourStopBtn = tEl.closest("[data-fh-tour-stop]");
      if (tourStopBtn) {
        state.tourMinimized = false;
        goToTourStop(Number(tourStopBtn.dataset.fhTourStop), true);
        return;
      }

      // Clear BOM button
      if (tEl.closest("#fhBomClear")) {
        state.bomItems = [];
        state.bomSourceTitle = t("已清空", "Cleared");
        renderBomTable();
        return;
      }

      // Close BOM add dropdown on outside click
      var dropEl = document.getElementById("fhBomAddDrop");
      if (dropEl && !dropEl.hidden && !tEl.closest(".fh-add-wrap")) {
        dropEl.hidden = true;
      }
    });

    // Input & Change events inside cockpit
    root.addEventListener("change", function (e) {
      if (e.target.id === "fhBomPreset") {
        var v = e.target.value;
        if (v.indexOf("ex:") === 0) {
          loadExampleIntoBom(Number(v.slice(3)));
        } else if (v.indexOf("idea:") === 0) {
          var id = Number(v.slice(5));
          var idea = IDEAS.find(function (x) { return x.id === id; });
          if (idea) {
            state.bomSourceTitle = idea.title;
            state.bomItems = (idea.bom || []).map(function (row) {
              var p = PART_BY_NAME[row.name];
              return { slug: p ? p.slug : "", name: p ? p.name : row.name, qty: Math.max(1, Number(row.qty) || 1), optional: !!row.optional };
            });
          }
        }
        renderBomTable();
      } else if (e.target.hasAttribute("data-fh-bom-qty")) {
        var idx = Number(e.target.dataset.fhBomQty);
        if (state.bomItems[idx]) {
          state.bomItems[idx].qty = Math.max(1, parseInt(e.target.value, 10) || 1);
          renderBomTable();
        }
      }
    });

    root.addEventListener("input", function (e) {
      if (e.target.id === "fhBomAddSearch") {
        var q = toSimp(e.target.value || "").toLowerCase().trim();
        var drop = document.getElementById("fhBomAddDrop");
        if (!drop) return;
        if (!q) { drop.hidden = true; return; }
        var hits = PARTS.filter(function (p) {
          return toSimp(p.name + " " + p.spec + " " + p.slug).toLowerCase().indexOf(q) >= 0;
        }).slice(0, 10);
        drop.innerHTML = hits.length
          ? hits.map(function (p) {
              return '<button type="button" class="fh-add-opt" data-fh-add-slug="' + esc(p.slug) + '">' +
                '<span>' + esc(p.name) + '</span><b class="fh-num">' + esc(priceRange(p.priceLow, p.priceHigh)) + '</b></button>';
            }).join("")
          : '<div style="padding:10px;color:var(--muted);font-size:12px">' + esc(t("找不到符合的零件", "No matching parts")) + '</div>';
        drop.hidden = false;
      } else if (e.target.id === "fhWallSearch") {
        state.wallQuery = e.target.value;
        render3dWall();
      }
    });

    // Shift tracker hover readout
    root.addEventListener("mouseover", function (e) {
      var cell = e.target.closest("[data-fh-shift]");
      if (!cell) return;
      var ro = document.getElementById("fhShiftReadout");
      if (ro) ro.textContent = cell.dataset.fhShift;
    });

    // Re-render bilingual cockpit strings whenever html[lang] changes (select or __ohbSetLang)
    var lastLang = document.documentElement.lang || "zh-HK";
    function syncLangUI() {
      var cur = document.documentElement.lang || "zh-HK";
      if (cur === lastLang) return;
      lastLang = cur;
      renderL2Sidebar();
      renderL3Rail();
      renderCockpit(root);
      renderTourIsland();
      var trig = document.querySelector(".fh-cmd-label");
      if (trig) trig.textContent = t("搜尋 1,215 零件 / 指令", "Search 1,215 parts");
      var cmdInp = document.getElementById("fhCmdInput");
      if (cmdInp) cmdInp.placeholder = t("搜尋 1,215 零件（支援繁簡／英文）、整機、創意、工位或指令…", "Search 1,215 parts, builds, ideas, stations, or commands…");
    }
    if (window.MutationObserver) {
      new MutationObserver(syncLangUI).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
    }
    var langSel = document.getElementById("ohbLangBtn");
    if (langSel) {
      langSel.addEventListener("change", function () { setTimeout(syncLangUI, 140); });
    }
  }

  /* ---------- Bootstrap ---------- */
  function init() {
    mountBackdropAndTopbar();
    var root = mountLayoutFrame();
    if (!root) return;
    renderCockpit(root);
    mountTourIsland();
    mountCmdPalette();
    bindGlobalEvents(root);
    document.documentElement.dataset.fhReady = "1";
    if (typeof window.__ohbMovePill === "function") {
      setTimeout(window.__ohbMovePill, 120);
    }
  }

  window.FABHARBOR_COCKPIT = {
    setStyle: setStyle,
    setLayout: setLayout,
    setRole: setRole,
    openCmd: openCmd,
    closeCmd: closeCmd,
    exportBomCsv: exportBomCsv,
    startTour: startTour,
    stopTour: stopTour,
    toggleKiosk: toggleKiosk,
    getState: function () {
      return {
        style: state.style,
        layout: state.layout,
        role: state.role,
        partsCount: METRICS.total,
        pricedCount: METRICS.pricedCount,
        unverifiedCount: METRICS.unverifiedCount,
        modelCount: METRICS.modelCount,
        bomItemsCount: state.bomItems.length,
        tourStop: state.tourStop,
        kiosk: state.kiosk
      };
    }
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", init);
  } else {
    init();
  }
})();
