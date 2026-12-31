#!/usr/bin/env python3
"""Regenerate index.html and data/parts.csv from data/parts.json + data/projects.json.

Standard library only. Data is embedded into index.html so the page works
both on GitHub Pages and opened as a local file (file://), where fetch()
of local JSON would be blocked.
"""
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load(name):
    with open(ROOT / "data" / name, encoding="utf-8") as f:
        return json.load(f)


def validate(parts, projects):
    errors = []
    slugs = [p["slug"] for p in parts]
    if len(slugs) != len(set(slugs)):
        errors.append("duplicate part slugs")
    for p in parts:
        if p["priceLow"] is None and p["priceKind"] != "unverified":
            errors.append(f"{p['name']}: null price but kind={p['priceKind']}")
        if p["priceLow"] is not None and p["priceHigh"] is not None and p["priceLow"] > p["priceHigh"]:
            errors.append(f"{p['name']}: priceLow > priceHigh")
        if p["verified"] and not p["sourceUrl"]:
            errors.append(f"{p['name']}: verified but no sourceUrl")
        # 防回退（2026-12-27 淘寶/京東回填後）：offers 區間合法，且主價必須能在
        # CNY offers 中找到同區間行，防止只改主價/只改 offers 造成比價表與卡片不一致
        for o in p.get("offers", []):
            if o.get("priceLow") is not None and o.get("priceHigh") is not None \
                    and o["priceLow"] > o["priceHigh"]:
                errors.append(f"{p['name']}: offer {o.get('channel')} priceLow > priceHigh")
        if p["priceLow"] is not None and p.get("offers") and not any(
                o.get("currency") == "CNY" and o.get("priceLow") == p["priceLow"]
                and o.get("priceHigh") == p["priceHigh"] for o in p["offers"]):
            errors.append(f"{p['name']}: main price not present in CNY offers")
        if p["image"] and not (ROOT / p["image"]).exists():
            errors.append(f"{p['name']}: image missing {p['image']}")
    known = set(slugs)
    for proj in projects["externalProjects"]:
        for slug in proj["parts"]:
            if slug not in known:
                errors.append(f"{proj['name']}: unknown part slug {slug}")
    # BOM closure: every part named in an example BOM must exist in parts.json
    names = {p["name"] for p in parts}
    for ex in projects["examples"]:
        for row in ex["bom"]:
            if row["name"] not in names:
                errors.append(f"{ex['title']}: BOM part not in parts.json: {row['name']}")
    return errors


def write_csv(parts):
    cols = ["id", "name", "slug", "category", "group", "spec", "priceLow", "priceHigh",
            "currency", "priceKind", "verified", "kindLabel", "sourceLabel", "sourceUrl",
            "checkedAt", "note", "image"]
    with open(ROOT / "data" / "parts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for p in parts:
            w.writerow({c: p.get(c) for c in cols})


TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-HK" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>FabHarbor · 智造港</title>
<link rel="icon" href="assets/brand/favicon.svg" type="image/svg+xml">
<meta name="description" content="由一粒元器件，到一座智慧工廠。做硬件之前先算賬：1215+ 項零件的價格（持續擴充、不定時更新），查不到的標待核實、不編價；方案先仿真，過關再買。25 個點子、63 個外部項目，健康手環 BOM ¥74 起。From a single component to a smart factory.">
<meta property="og:title" content="FabHarbor · 智造港">
<meta property="og:description" content="由一粒元器件，到一座智慧工廠。From a single component to a smart factory. 1215+ 項零件價格，持續擴充，待核實不編價，仿真過關再買。">
<meta property="og:image" content="assets/brand/hero.svg">
<meta property="og:site_name" content="FabHarbor · 智造港">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<script>
// 主題預置：避免首屏閃爍。偏好 light/dark/system，默認 system。
(function(){try{var p=localStorage.getItem("ohb-theme")||"system";
var dark=p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches);
document.documentElement.dataset.theme=dark?"dark":"light";
document.documentElement.dataset.themePref=p;}catch(e){}})();
</script>
<script src="assets/cockpit/cockpit-config.js"></script>
<style>
:root{
  --topbar-h:61px;
  --bg:#f4f6f5;--surface:#fff;--surface2:#eef2f0;--ink:#16211c;--muted:#52625a;
  --line:#d9e1dc;--accent:#0b7a6e;--accent-ink:#fff;--accent-soft:#e0f2ee;
  --amber:#9a5b00;--amber-soft:#fdf0d7;--red:#b3261e;--red-soft:#fdecea;
  --blue:#1d4ed8;--blue-soft:#e3ebfd;--imgbg:#fbfcfb;--shadow:0 1px 2px rgba(20,40,32,.05);
  --shadow-hover:0 8px 24px rgba(20,40,32,.12);--radius:14px;
}
html[data-theme="dark"]{
  --bg:#0e1316;--surface:#171e23;--surface2:#1f282f;--ink:#edf3f0;--muted:#a9bab1;
  --line:#2a363e;--accent:#2dd4bf;--accent-ink:#06231f;--accent-soft:#123b35;
  --amber:#fbbf24;--amber-soft:#3a2c07;--red:#f87171;--red-soft:#3d1714;
  --blue:#93c5fd;--blue-soft:#1b2c4d;--imgbg:#f4f6f5;--shadow:none;
  --shadow-hover:0 8px 24px rgba(0,0,0,.45);
}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
  font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",system-ui,sans-serif;
  line-height:1.55;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
button,input,select{font:inherit;color:inherit}
:focus-visible{outline:3px solid var(--accent);outline-offset:2px;border-radius:6px}
.wrap{max-width:1280px;margin:0 auto;padding:0 18px 64px}

/* ---------- 頂欄 ---------- */
.topbar{position:sticky;top:0;z-index:50;background:var(--bg);
  backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:1280px;margin:0 auto;padding:6px 18px;display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.brand{font-weight:800;font-size:17px;color:var(--ink);text-decoration:none;white-space:nowrap;display:inline-flex;align-items:center}
.brand i{color:var(--accent);font-style:normal}
.brand-logo{display:block;height:36px;width:auto}
.brand-logo-dark{display:none}
html[data-theme="dark"] .brand-logo-light{display:none}
html[data-theme="dark"] .brand-logo-dark{display:block}
@media(max-width:520px){.brand-logo{height:31px}}
.topnav{display:flex;gap:4px;margin-right:auto}
.topnav a{color:var(--muted);text-decoration:none;font-size:14px;padding:8px 7px;white-space:nowrap;border-radius:8px;min-height:40px;display:inline-flex;align-items:center}
.topnav a:hover{background:var(--surface2);color:var(--ink)}
.topbtn{white-space:nowrap;flex:none;display:inline-flex;align-items:center;gap:6px;min-height:36px;padding:6px 12px;border-radius:10px;
  border:1px solid var(--line);background:var(--surface);color:var(--ink);text-decoration:none;font-size:14px;font-weight:600}
.topbtn:hover{border-color:var(--accent);color:var(--accent)}
.deploy{position:relative}
.deploy summary{list-style:none;cursor:pointer}
.deploy summary::-webkit-details-marker{display:none}
.deploy-menu{position:absolute;right:0;top:calc(100% + 8px);min-width:220px;background:var(--surface);
  border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow-hover);padding:8px;z-index:60}
.deploy-menu a{display:flex;justify-content:space-between;gap:12px;padding:10px 12px;border-radius:8px;
  color:var(--ink);text-decoration:none;font-size:14px;min-height:40px;align-items:center}
.deploy-menu a:hover{background:var(--surface2)}
.deploy-menu small{color:var(--muted)}
.seg{flex:none;display:inline-flex;background:var(--surface2);border:1px solid var(--line);border-radius:11px;padding:3px;gap:2px}
.seg button{border:0;background:transparent;color:var(--muted);padding:5px 10px;border-radius:8px;
  cursor:pointer;font-size:13px;min-height:30px;white-space:nowrap;font-weight:600}
.seg button[aria-pressed="true"]{background:var(--surface);color:var(--ink);box-shadow:var(--shadow)}

/* ---------- 頭部 ---------- */
.hero{padding:10px 0 2px}
h1{font-size:clamp(22px,3vw,28px);margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--muted);max-width:820px;margin:0;line-height:1.75}
.stats{display:flex;gap:8px;flex-wrap:nowrap;overflow-x:auto;margin:10px 0 2px;padding-bottom:2px;scrollbar-width:none}
.hero .sub,h1+p.sub{display:-webkit-box;-webkit-line-clamp:1;-webkit-box-orient:vertical;overflow:hidden;line-height:1.5;font-size:14px;max-width:none}
.stat{flex:1 0 auto;display:flex;align-items:baseline;gap:6px;white-space:nowrap;background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:6px 12px;box-shadow:var(--shadow)}
.stat b{font-size:17px;display:inline;line-height:1.2;font-variant-numeric:tabular-nums}
.stat span{font-size:12px;color:var(--muted)}
h2{font-size:22px;margin:42px 0 6px;scroll-margin-top:76px}
h3.cat{font-size:16px;margin:26px 0 12px;color:var(--muted)}

/* ---------- 佈局：篩選欄 + 主區 ---------- */
.layout{display:grid;grid-template-columns:260px 1fr;gap:18px;align-items:start;margin-top:8px}
aside.filters{position:sticky;top:calc(var(--topbar-h) + 11px);z-index:30;max-height:calc(100dvh - var(--topbar-h) - 23px);overflow-y:auto;overscroll-behavior:contain;scrollbar-gutter:stable;background:var(--surface);border:1px solid var(--line);
  border-radius:var(--radius);padding:12px;box-shadow:var(--shadow)}
.filters h3{font-size:13px;margin:12px 0 6px;color:var(--muted);letter-spacing:.04em}
.filters h3:first-child{margin-top:0}
.fbtn{display:flex;justify-content:space-between;align-items:flex-start;gap:8px;line-height:1.45;overflow-wrap:anywhere;width:100%;text-align:left;
  border:0;background:transparent;padding:6px 10px;border-radius:9px;cursor:pointer;font-size:14px;min-height:34px;color:var(--ink)}
.fbtn:hover{background:var(--surface2)}
.fbtn[aria-pressed="true"]{background:var(--accent-soft);color:var(--accent);font-weight:700}
.fbtn .n{flex:none;padding-top:2px;font-size:12px;color:var(--muted);font-variant-numeric:tabular-nums}
.fbtn[aria-pressed="true"] .n{color:var(--accent)}
.chips{display:flex;flex-wrap:wrap;gap:7px}
.chip{border:1px solid var(--line);background:var(--surface);color:var(--muted);border-radius:999px;
  padding:6px 11px;font-size:13px;cursor:pointer;min-height:34px;font-weight:600}
.chip:hover{border-color:var(--accent);color:var(--accent)}
.chip[aria-pressed="true"]{background:var(--accent);border-color:var(--accent);color:var(--accent-ink)}
.clearbtn{width:100%;margin-top:18px;min-height:42px;border-radius:10px;border:1px dashed var(--line);
  background:transparent;color:var(--muted);cursor:pointer;font-size:14px}
.clearbtn:hover{color:var(--red);border-color:var(--red)}
.filter-toggle{display:none}

/* ---------- 工具欄 ---------- */
.toolbar{position:sticky;top:var(--topbar-h);z-index:45;background:var(--bg);border-bottom:1px solid var(--line);
  backdrop-filter:blur(10px);padding:6px 0;display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.search{flex:1;min-width:200px;position:relative}
.search input{width:100%;min-height:40px;padding:8px 14px 8px 38px;border:1px solid var(--line);
  border-radius:12px;background:var(--surface);font-size:15px;box-shadow:var(--shadow)}
.search input::placeholder{color:var(--muted)}
.search svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);color:var(--muted);pointer-events:none}
.toolbar select{min-height:40px;padding:8px 10px;border:1px solid var(--line);border-radius:12px;
  background:var(--surface);font-size:14px;box-shadow:var(--shadow)}
.count{color:var(--muted);font-size:13px;margin:6px 0 8px;font-variant-numeric:tabular-nums}
.count b{color:var(--ink)}

/* ---------- 零件卡片（網格） ---------- */
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(228px,1fr));gap:12px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);overflow:hidden;
  display:flex;flex-direction:column;box-shadow:var(--shadow);transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}
.card:hover{transform:translateY(-3px);box-shadow:var(--shadow-hover);border-color:var(--accent)}
.thumb{background:var(--imgbg);height:108px;flex:none;display:flex;align-items:center;justify-content:center;padding:4px}
.thumb img{width:100%;height:100%;object-fit:contain}
.noimg{color:#7a8a81;font-size:13px;text-align:center}
.cbody{padding:8px 10px 9px;display:flex;flex-direction:column;gap:3px;flex:1}
.name{font-weight:700;font-size:15px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.spec{color:var(--muted);font-size:13px;line-height:1.5;display:-webkit-box;-webkit-line-clamp:2;
  -webkit-box-orient:vertical;overflow:hidden;min-height:0}
.amz{font-size:12.5px;color:var(--muted,#667);font-variant-numeric:tabular-nums;line-height:1.35}.amz b{color:#b7791f;font-weight:700}.amz a{color:inherit}
.price{font-size:18px;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums;line-height:1.25}
.price.none{color:var(--amber);font-size:16px}
.tags{display:flex;gap:6px;flex-wrap:wrap;align-items:center}
.tag{font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.tag.ver{background:var(--accent-soft);color:var(--accent)}
.tag.ref{background:var(--blue-soft);color:var(--blue)}
.tag.warn{background:var(--amber-soft);color:var(--amber)}
.tag.cat{font-weight:600}
.tag.date,.card .meta .date{display:none}
.note{font-size:12px;color:var(--muted);line-height:1.5;display:-webkit-box;-webkit-line-clamp:1;
  -webkit-box-orient:vertical;overflow:hidden}
.src{margin-top:auto;padding-top:4px;justify-content:flex-end;font-size:12px;color:var(--muted);display:flex;justify-content:space-between;gap:8px;align-items:center}
.src a{color:var(--accent);text-decoration:none;font-weight:600;white-space:nowrap}
.src a:hover{text-decoration:underline}

/* ---------- 緊湊列表視圖 ---------- */
.grid.list{grid-template-columns:1fr;gap:8px}
.grid.list .card{flex-direction:row;align-items:stretch}
.grid.list .thumb{width:96px;flex:0 0 96px;height:auto;min-height:104px;padding:8px}
.grid.list .cbody{display:grid;grid-template-columns:1.4fr 1.6fr auto;gap:4px 18px;align-items:center;padding:10px 16px}
.grid.list .name{grid-column:1}
.grid.list .spec{grid-column:2;grid-row:1;min-height:0;-webkit-line-clamp:2}
.grid.list .price{grid-column:3;grid-row:1;text-align:right;font-size:19px}
.grid.list .tags{grid-column:1}
.grid.list .note{display:none}
.grid.list .src{grid-column:2/4;margin:0;padding:0;justify-content:flex-end;gap:16px}

/* ---------- 項目區 ---------- */
.pgrid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
.proj,.ext{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:16px;box-shadow:var(--shadow);transition:transform .16s ease,box-shadow .16s ease,border-color .16s ease}
.proj:hover,.ext:hover{transform:translateY(-2px);box-shadow:var(--shadow-hover);border-color:var(--accent)}
.proj-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.proj .total{font-weight:800;color:var(--accent);white-space:nowrap;font-variant-numeric:tabular-nums}
.bom{list-style:none;margin:10px 0 4px;padding:0;font-size:13px}
.bom li{display:flex;justify-content:space-between;gap:12px;padding:4px 0;border-top:1px dashed var(--line);color:var(--muted)}
.bom li b{color:var(--ink);font-weight:600;font-variant-numeric:tabular-nums;white-space:nowrap}
.meta{font-size:12px;color:var(--muted);line-height:1.7}
.ext a.title{color:var(--ink);font-weight:700;text-decoration:none;font-size:15px}
.ext a.title:hover{color:var(--accent)}
.lic{font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--accent-soft);color:var(--accent)}
.lic.copyleft{background:var(--amber-soft);color:var(--amber)}
.lic.noncom{background:var(--red-soft);color:var(--red)}
.lic.unknown{background:var(--surface2);color:var(--muted)}
.stars{color:var(--amber);letter-spacing:2px;font-size:13px}
.empty{color:var(--muted);padding:40px 0;text-align:center}
.sim-badge{display:inline-block;font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.sim-badge.pass{background:var(--accent-soft);color:var(--accent)}
.sim-badge.mid{background:var(--amber-soft);color:var(--amber)}
.flow{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px;margin-top:16px}
.flow .step{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow)}
.flow .step b{color:var(--accent)}
.flow .who{font-size:12px;color:var(--muted);margin:6px 0}
.gate{margin-top:16px;padding:12px 16px;border:1px solid var(--amber);background:var(--amber-soft);border-radius:var(--radius);font-size:14px}
.simtable{width:100%;border-collapse:collapse;margin-top:16px;font-size:14px}
.simtable th,.simtable td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}
.stages{display:flex;gap:4px;flex-wrap:wrap;margin:8px 0}
.stages span{font-size:11px;padding:3px 8px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.stages span.done{background:var(--accent-soft);color:var(--accent);font-weight:700}
.stages span.pending{background:var(--amber-soft);color:var(--amber);font-weight:700}
footer{margin-top:52px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted);font-size:13px;line-height:1.85}
footer a{color:var(--accent)}

/* ---------- 移動端 ---------- */
@media (max-width:900px){
  .layout{grid-template-columns:1fr}
  aside.filters{position:static;display:none}
  aside.filters.open{display:block;max-height:70vh;overflow-y:auto;overscroll-behavior:contain}
  .filters .chips{flex-wrap:nowrap;overflow-x:auto;padding-bottom:4px;scrollbar-width:none}
  .filters .chip{flex:none}
  .filter-toggle{display:inline-flex}
  .toolbar{top:var(--topbar-h)}
  .topnav{display:none}
}
@media (max-width:560px){
  .wrap{padding:0 12px 48px}
  .grid{grid-template-columns:repeat(2,1fr);gap:10px}
  .grid.list{grid-template-columns:1fr}
  .grid.list .thumb{width:72px;flex-basis:72px}
  .grid.list .cbody{grid-template-columns:1fr auto}
  .grid.list .spec{display:none}
  .grid.list .price{grid-column:2}
  .grid.list .src{grid-column:1/3}
  .pgrid{grid-template-columns:1fr}
  .price{font-size:18px}
  .spec{min-height:0}
  .brand{font-size:15px}
  h1{font-size:20px}
  .stats{margin:6px 0 0}
  .stat{padding:4px 10px}
  .count{margin:4px 0 6px}
  .brand i{display:none}
  .topbar-in{gap:8px;padding:6px 12px;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  .seg button{padding:5px 8px;font-size:12px}
  .hero{padding:10px 0 0}
  .toolbar{flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
  .search{min-width:118px}
  .toolbar select{max-width:104px}
  .thumb{height:100px}
  .grid:not(.list) .note{display:none}
  .spec{-webkit-line-clamp:1}
  .tags .tag:not(.ver):not(.ref):not(.warn){display:none}
  .card .meta .cat-tag,.card .meta span:not(.badge):not(.cat-tag){display:none}
  .topbtn{padding:8px 10px}
}

.spark{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow);margin-top:16px}
.spark-slots{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:12px;margin:12px 0}
.spark-slot label{display:block;font-size:12px;color:var(--muted);margin-bottom:6px;font-weight:700}
.spark-slot select{width:100%;min-height:44px;padding:10px;border:1px solid var(--line);border-radius:10px;background:var(--surface);color:var(--ink);font-size:15px}
.spark-actions{display:flex;gap:10px;flex-wrap:wrap}
.sparkbtn{min-height:44px;padding:10px 18px;border-radius:10px;border:1px solid var(--accent);background:var(--accent);color:#fff;font-weight:700;cursor:pointer}
.sparkbtn.ghost{background:transparent;color:var(--accent)}
.spark-out{margin-top:14px;border-top:1px dashed var(--line);padding-top:12px;line-height:1.7}
.idea .scores{display:grid;grid-template-columns:1fr 1fr;gap:4px 14px;margin:10px 0;font-size:12px;color:var(--muted)}
.scorebar{display:flex;align-items:center;gap:6px}.scorebar .segs{display:flex;gap:2px}
.scorebar i{width:14px;height:8px;border-radius:2px;background:var(--surface2);display:inline-block}
.scorebar i.on{background:var(--accent)}
.stagebar{display:flex;gap:4px;margin:10px 0}
.stagebar div{flex:1;text-align:center;font-size:10px;color:var(--muted)}
.stagebar i{display:block;height:4px;border-radius:2px;background:var(--surface2);margin-bottom:3px}
.stagebar .done{color:var(--accent);font-weight:700}.stagebar .done i{background:var(--accent)}
.stagebar .current{color:var(--amber,#d98a1f);font-weight:700}.stagebar .current i{background:var(--amber,#d98a1f)}
.idea details{margin-top:8px}.idea summary{cursor:pointer;color:var(--accent);font-weight:700;min-height:32px}
.idea .detail{font-size:13px;line-height:1.7;color:var(--muted);white-space:pre-wrap}


/* ---------- 3D/熱點板卡查看器（靈感：瀏覽器內硬件説明書式交互，自寫實現） ---------- */
.bv{margin:14px 0;border:1px solid var(--line);border-radius:14px;overflow:hidden;background:#0d1620;color:#dbe7f3}
.bv-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:10px 12px;background:#101d2b;border-bottom:1px solid #1e3448}
.bv-head b{font-size:14px;color:#fff}
.bv-head .bv-tag{font-size:11px;color:#7fd8c9;border:1px solid #1f4a44;border-radius:999px;padding:2px 8px}
.bv-tools{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap}
.bv-tools button{border:1px solid #2a4a63;background:#152636;color:#cfe3f2;border-radius:8px;padding:6px 10px;font-size:12px;cursor:pointer;min-height:32px}
.bv-tools button:hover,.bv-tools button[aria-pressed="true"]{border-color:#2dd4bf;color:#2dd4bf}
.bv-stage{position:relative;height:340px;perspective:1100px;overflow:hidden;touch-action:none;cursor:grab;
  background:radial-gradient(600px 300px at 50% 38%,#17314a 0%,#0d1620 70%)}
.bv-stage:active{cursor:grabbing}
.bv-scene{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;transform-style:preserve-3d}
.bv-board{position:relative;width:min(430px,86%);aspect-ratio:1.55;transform-style:preserve-3d;will-change:transform}
.bv-face{position:absolute;inset:0;border-radius:14px;backface-visibility:hidden;-webkit-backface-visibility:hidden;
  background:linear-gradient(145deg,#14532d,#166534 55%,#14532d);border:2px solid #22c55e55;
  box-shadow:0 24px 50px rgba(0,0,0,.55),inset 0 0 0 6px #00000022}
.bv-face.back{transform:rotateY(180deg);background:linear-gradient(145deg,#134e2a,#14532d 55%,#0f3d22)}
.bv-face::before{content:"";position:absolute;inset:10px;border:1px dashed #ffffff2e;border-radius:10px;pointer-events:none}
.bv-silkscreen{position:absolute;left:14px;bottom:10px;font-size:11px;letter-spacing:.14em;color:#bbf7d0aa;font-family:ui-monospace,monospace}
.bv-comp{position:absolute;border-radius:6px;background:linear-gradient(160deg,#1f2937,#111827);border:1px solid #4b5563;
  color:#e5e7eb;font-size:10px;display:flex;align-items:center;justify-content:center;text-align:center;
  padding:2px;line-height:1.25;transform:translateZ(14px);transition:box-shadow .18s,border-color .18s}
.bv-comp small{display:block;color:#9ca3af;font-size:9px}
.bv-comp.hot{border-color:#2dd4bf;box-shadow:0 0 0 2px #2dd4bf88,0 0 22px #2dd4bf66}
.bv-comp.dim{opacity:.45}
.bv-hotspot{position:absolute;width:24px;height:24px;margin:-12px 0 0 -12px;border-radius:50%;z-index:3;
  border:2px solid #2dd4bf;background:#0d9488cc;color:#fff;font-size:11px;font-weight:800;cursor:pointer;
  display:flex;align-items:center;justify-content:center;transform:translateZ(30px);padding:0}
.bv-hotspot:hover,.bv-hotspot.sel{background:#2dd4bf;color:#04211c;box-shadow:0 0 0 5px #2dd4bf44}
.bv-hotspot.step-lit{animation:bvPulse 1s ease-in-out infinite alternate}
@keyframes bvPulse{from{box-shadow:0 0 0 2px #f59e0b66}to{box-shadow:0 0 0 8px #f59e0b33}}
.bv-hint{position:absolute;left:10px;bottom:8px;font-size:11px;color:#8fb3cc;pointer-events:none}
.bv-body{display:grid;grid-template-columns:180px 1fr;gap:0;background:#0f1c29}
.bv-index{border-right:1px solid #1e3448;padding:10px;max-height:260px;overflow:auto}
.bv-index h5{margin:8px 0 6px;font-size:11px;color:#7fd8c9;letter-spacing:.1em}
.bv-index button{display:flex;gap:7px;align-items:center;width:100%;text-align:left;border:0;background:transparent;
  color:#cfe3f2;font-size:12.5px;padding:6px 7px;border-radius:7px;cursor:pointer;min-height:32px}
.bv-index button:hover,.bv-index button.sel{background:#17314a;color:#fff}
.bv-index .no{flex:none;width:18px;height:18px;border-radius:50%;background:#0d9488;color:#fff;font-size:10px;
  font-weight:800;display:flex;align-items:center;justify-content:center}
.bv-detail{padding:12px 14px;min-height:150px}
.bv-detail h4{margin:0 0 6px;color:#fff;font-size:15px}
.bv-detail p{margin:5px 0;font-size:13px;line-height:1.65;color:#c3d5e6}
.bv-detail .pins{font-family:ui-monospace,monospace;font-size:12px;color:#7fd8c9;background:#0a141f;
  border:1px solid #1e3448;border-radius:8px;padding:8px 10px;white-space:pre-wrap}
.bv-detail a{color:#2dd4bf}
.bv-note{padding:8px 12px;font-size:11.5px;color:#8fb3cc;background:#0d1826;border-top:1px solid #1e3448;line-height:1.6}
.bom-table tr.bv-row-hot td{background:var(--accent-soft)}
.asm-steps li{cursor:pointer}
.asm-steps li.bv-step-sel{outline:2px solid var(--accent);outline-offset:3px;border-radius:8px}
@media (max-width:640px){.bv-stage{height:290px}.bv-body{grid-template-columns:1fr}
  .bv-index{border-right:0;border-bottom:1px solid #1e3448;max-height:150px}}
/* ---------- 頂部雙 Tab：BOM 價格冊（默認）/ AI 硬件創意流水線（與網站版對齊） ---------- */
:root{--maintabs-h:64px}
.maintabs{position:sticky;top:var(--topbar-h);z-index:49;display:flex;gap:6px;padding:10px 0 8px;background:var(--bg)}
.maintabs button{flex:1 1 0;min-width:0;min-height:46px;border:1px solid var(--line);border-radius:14px;background:var(--surface);color:var(--muted);font-size:16px;font-weight:700;cursor:pointer;padding:8px 6px}
.maintabs button small{display:block;font-size:12px;font-weight:500;margin-top:2px}
.maintabs button[aria-selected="true"]{background:var(--accent);border-color:transparent;color:var(--accent-ink)}
.maintabs button[aria-selected="true"] small{opacity:.85}
@media (max-width:720px){:root{--maintabs-h:62px}.maintabs button{font-size:15px;min-height:44px}.maintabs button small{display:none}}
.flowbar{top:calc(var(--topbar-h) + var(--maintabs-h))}
.toolbar{top:calc(var(--topbar-h) + var(--maintabs-h))}
aside.filters{top:calc(var(--topbar-h) + var(--maintabs-h) + 11px);
  max-height:calc(100dvh - var(--topbar-h) - var(--maintabs-h) - 23px)}
h2,.anchor-sec{scroll-margin-top:calc(var(--topbar-h) + var(--maintabs-h) + var(--flowbar-h) + 14px)}
@media (prefers-reduced-motion:reduce){.bv-hotspot.step-lit{animation:none}}

/* 真 GLB 模型查看器 */
.bv-mv{width:100%;height:340px;display:block;background:radial-gradient(600px 300px at 50% 38%,#17314a 0%,#0d1620 70%);--poster-color:transparent}
.bv-loading{display:flex;align-items:center;justify-content:center;height:340px;color:#8fb3cc;font-size:13px;text-align:center;padding:16px}
.mv-hot{width:24px;height:24px;border-radius:50%;border:2px solid #2dd4bf;background:#0d9488cc;color:#fff;
  font-size:11px;font-weight:800;cursor:pointer;display:flex;align-items:center;justify-content:center;padding:0}
.mv-hot:hover,.mv-hot.sel{background:#2dd4bf;color:#04211c;box-shadow:0 0 0 5px #2dd4bf44}
.mv-hot.step-lit{animation:bvPulse 1s ease-in-out infinite alternate}
.m3d-overlay{position:fixed;inset:0;z-index:200;background:rgba(6,12,18,.72);display:flex;align-items:center;justify-content:center;padding:14px}
.m3d-box{width:min(860px,100%);max-height:92dvh;overflow:auto;border-radius:14px;background:#0d1620;color:#dbe7f3;border:1px solid #1e3448}
.m3d-head{display:flex;align-items:center;gap:8px;flex-wrap:wrap;padding:10px 12px;background:#101d2b;border-bottom:1px solid #1e3448}
.m3d-head b{font-size:14px;color:#fff}
.m3d-stage{height:auto}
.btn3d{margin-top:8px;border:1px solid var(--accent);color:var(--accent);background:transparent;border-radius:8px;
  padding:6px 12px;font-size:12.5px;font-weight:700;cursor:pointer;min-height:32px}
.btn3d:hover{background:var(--accent-soft)}
/* kaataa式統一3D shell（文檔 3D 查看器：深青標題欄/藥丸按鈕/側邊特寫/中英切換） */
.m3d-overlay{background:rgba(4,18,24,.84);backdrop-filter:blur(8px)}
.m3d-box{width:min(1080px,100%);border-radius:20px;background:#0a1a22;color:#eaf4f2;border:1px solid #1d3d4a;box-shadow:0 30px 80px rgba(0,0,0,.5)}
.m3d-box .m3d-head{display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;padding:16px 22px;background:rgba(10,26,34,.94);color:#eaf4f2;border-bottom:1px solid #1d3d4a}
.m3d-box .m3d-head b{font-size:clamp(19px,2.6vw,27px);color:#fff;letter-spacing:.01em}
.m3d-box .m3d-head .bv-tag{display:block;margin-top:4px;color:#9fc4bd;border:0;padding:0;font-size:13px}
.m3d-title{min-width:min(320px,100%)}
.m3d-box .m3d-head .bv-tools{display:flex;gap:8px;flex-wrap:wrap;margin-left:auto}
.m3d-box .m3d-head .bv-tools button{background:#123240;color:#dff3ef;border:1px solid #26566a;border-radius:999px;padding:9px 15px;font-size:14px;cursor:pointer;min-height:40px}
.m3d-box .m3d-head .bv-tools button:hover{background:#1a4a5e;border-color:#2dd4bf;color:#fff}
.m3d-box .m3d-head .bv-tools button[aria-pressed="true"]{background:#0e9f8f;border-color:#0e9f8f;color:#fff}
.m3d-stage{position:relative;background:radial-gradient(760px 420px at 50% 38%,#14384a 0%,#071e27 72%)}
.m3d-stage .bv-mv{height:min(52dvh,500px);min-height:330px;background:transparent}
.m3d-stage .drag-hint{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;pointer-events:none;background:rgba(10,26,34,.78);color:#7fe8d8;font-size:12.5px;font-weight:700;padding:7px 15px;border-radius:999px;border:1px solid #26566a;white-space:nowrap}
.m3d-box .mv-hot{background:#0e9f8f;border:2px solid #eafffb;box-shadow:0 4px 14px rgba(0,0,0,.45)}
.m3d-box .mv-hot:hover,.m3d-box .mv-hot.sel{background:#2dd4bf;color:#04211c}
.m3d-box .bv-body{grid-template-columns:250px 1fr;background:#0d222d}
.m3d-box .bv-index{border-right:1px solid #1d3d4a;padding:16px;max-height:300px}
.m3d-box .bv-index h5{color:#7fe8d8;font-size:12px;letter-spacing:.12em}
.m3d-box .bv-index button{color:#c6ddd8;border-radius:999px;padding:7px 10px}
.m3d-box .bv-index button:hover,.m3d-box .bv-index button.sel{background:#123240;color:#fff}
.m3d-box .bv-detail{padding:18px 20px}
.m3d-box .bv-detail h4{font-size:20px;color:#fff}
.m3d-box .bv-detail p{color:#c6ddd8;line-height:1.7}
.m3d-box .bv-note{background:#0a1a22;color:#8aa8a2;border-top:1px solid #1d3d4a;padding:10px 16px}
.m3d-box .m3d-link{display:inline-flex;align-items:center;padding:9px 15px;border:1px solid #0e9f8f;border-radius:999px;color:#7fe8d8;font-size:14px;text-decoration:none;background:rgba(14,159,143,.14)}
@media(max-width:640px){.m3d-box .m3d-head{padding:13px 15px}.m3d-stage .bv-mv{height:320px;min-height:300px}.m3d-box .bv-body{grid-template-columns:1fr}.m3d-box .bv-index{border-right:0;border-bottom:1px solid #1d3d4a;max-height:150px}}

@media (max-width:640px){.bv-mv{height:290px}.bv-loading{height:290px}}
/* ---------- 五段工作流：流程條 / 段位篩選 / 詳情抽屜 ---------- */
:root{--flowbar-h:47px}
.stage-eyebrow{display:block;font-size:12px;font-weight:800;letter-spacing:.14em;color:var(--accent);margin-bottom:2px}
.anchor-sec{scroll-margin-top:calc(var(--topbar-h) + var(--flowbar-h) + 14px)}
h2{scroll-margin-top:calc(var(--topbar-h) + var(--flowbar-h) + 14px)}
.flowbar{position:sticky;top:var(--topbar-h);z-index:48;background:var(--bg);
  border-bottom:1px solid var(--line);padding:6px 0;margin-top:10px}
.flowbar-in{display:flex;gap:6px;align-items:stretch}
.flow-step{flex:1;min-width:0;display:flex;align-items:center;gap:8px;padding:6px 10px;border-radius:11px;
  border:1px solid var(--line);background:var(--surface);color:var(--muted);text-decoration:none;box-shadow:var(--shadow)}
.flow-step:hover{border-color:var(--accent);color:var(--ink)}
.flow-step .fno{flex:none;width:22px;height:22px;border-radius:50%;background:var(--surface2);color:var(--muted);
  display:inline-flex;align-items:center;justify-content:center;font-size:12px;font-weight:800}
.flow-step .ftxt{min-width:0;line-height:1.3}
.flow-step .fname{display:block;font-size:14px;font-weight:700;color:var(--ink);white-space:nowrap}
.flow-step .fout{display:block;font-size:11px;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.flow-step .fcount{margin-left:auto;flex:none;font-size:11px;font-weight:700;padding:2px 7px;border-radius:999px;
  background:var(--surface2);color:var(--muted);font-variant-numeric:tabular-nums}
.flow-step.active{border-color:var(--accent);background:var(--accent-soft)}
.flow-step.active .fno{background:var(--accent);color:var(--accent-ink)}
.flow-step.active .fname{color:var(--accent)}
.flow-arrow{flex:none;align-self:center;color:var(--muted);font-size:13px}
.toolbar{top:calc(var(--topbar-h) + var(--flowbar-h))}
aside.filters{top:calc(var(--topbar-h) + var(--flowbar-h) + 11px);
  max-height:calc(100dvh - var(--topbar-h) - var(--flowbar-h) - 23px)}
.idea-filters{display:flex;gap:7px;flex-wrap:wrap;margin:14px 0 2px}
.idea-filters .chip .n{font-variant-numeric:tabular-nums;opacity:.75;margin-left:4px}
.proj[data-open-idea],.proj[data-open-example],.ext[data-open-external]{cursor:pointer}
.ext3d-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px}
.ext3d-chips button{border:1px solid #1e3448;background:#101d2b;color:#dbe7f3;border-radius:999px;padding:6px 12px;font-size:12.5px;cursor:pointer;min-height:34px}
.ext3d-chips button.sel{border-color:#2dd4bf;color:#2dd4bf}
.ext-src-btn{display:inline-block;border:1px solid var(--accent);color:var(--accent);border-radius:10px;padding:10px 18px;font-weight:800;text-decoration:none}
.tag.lic-bad{color:#b3261e;background:#fdecea}
.ext .ext-hint{color:var(--accent);font-weight:700;font-size:12.5px;margin-top:8px}
.proj[data-open-idea]:active,.proj[data-open-example]:active{transform:translateY(0) scale(.995);border-color:var(--accent)}
.next-line{display:flex;justify-content:space-between;gap:10px;align-items:baseline;margin:8px 0 0;
  font-size:12px;color:var(--muted);line-height:1.5}
.next-line .nxt{min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.next-line .nxt b{color:var(--amber)}
.next-line .stars{flex:none}
.card-hint{margin-top:6px;color:var(--accent);font-weight:700;font-size:13px;line-height:1.4}
.finished-empty{border:1px dashed var(--line);border-radius:var(--radius);padding:16px;color:var(--muted);
  background:var(--surface);font-size:14px;line-height:1.7;margin-top:12px}

/* 抽屜 */
.drawer-overlay{position:fixed;inset:0;background:rgba(10,20,16,.45);z-index:200;opacity:0;pointer-events:none;transition:opacity .22s ease}
.drawer-overlay.open{opacity:1;pointer-events:auto}
.drawer{position:fixed;top:0;right:0;height:100dvh;width:min(640px,100vw);z-index:201;background:var(--bg);
  box-shadow:-12px 0 40px rgba(10,25,20,.25);transform:translateX(102%);transition:transform .26s ease;
  display:flex;flex-direction:column;visibility:hidden}
.drawer.open{transform:translateX(0);visibility:visible}
.drawer-head{flex:none;background:var(--surface);border-bottom:1px solid var(--line);padding:16px 20px 12px}
.drawer-head-row{display:flex;gap:12px;align-items:flex-start}
.drawer-title{font-size:20px;font-weight:800;line-height:1.35;margin:0;flex:1}
.drawer-close{flex:none;width:38px;height:38px;border-radius:10px;border:1px solid var(--line);
  background:var(--surface);color:var(--ink);font-size:17px;cursor:pointer;line-height:1}
.drawer-close:hover{border-color:var(--accent);color:var(--accent)}
.drawer-pitch{color:var(--muted);margin:8px 0 0;line-height:1.65;font-size:14px}
.drawer-chips{display:flex;gap:6px;flex-wrap:wrap;margin-top:10px;align-items:center}
.drawer-total{margin-left:auto;font-weight:800;color:var(--accent);font-variant-numeric:tabular-nums}
.drawer-nav{flex:none;display:flex;gap:6px;overflow-x:auto;scrollbar-width:none;background:var(--surface);
  border-bottom:1px solid var(--line);padding:8px 20px}
.drawer-nav button{flex:none;border:1px solid var(--line);background:var(--surface);color:var(--muted);
  border-radius:999px;padding:6px 12px;font-size:13px;font-weight:700;cursor:pointer;min-height:34px}
.drawer-nav button:hover{border-color:var(--accent);color:var(--accent)}
.drawer-nav button.cur{border-color:var(--accent);background:var(--accent-soft);color:var(--accent)}
.drawer-nav button.done{color:var(--accent)}
.drawer-body{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:16px 20px 40px;scroll-behavior:smooth}
.dsec{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);
  padding:16px;margin-bottom:14px;box-shadow:var(--shadow)}
.dsec.current{border-color:var(--accent);box-shadow:0 0 0 1px var(--accent),var(--shadow)}
.dsec.locked{border-style:dashed}
.dsec.locked .dsec-head h3{color:var(--muted)}
.dsec-head{display:flex;align-items:center;gap:10px}
.dsec-num{flex:none;width:26px;height:26px;border-radius:50%;background:var(--surface2);color:var(--muted);
  display:inline-flex;align-items:center;justify-content:center;font-size:13px;font-weight:800}
.dsec.done .dsec-num{background:var(--accent);color:var(--accent-ink)}
.dsec.current .dsec-num{background:var(--amber-soft);color:var(--amber);box-shadow:inset 0 0 0 2px var(--amber)}
.dsec-head h3{margin:0;font-size:16px;flex:1}
.state-chip{flex:none;font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:var(--surface2);color:var(--muted)}
.state-chip.done{background:var(--accent-soft);color:var(--accent)}
.state-chip.current{background:var(--amber-soft);color:var(--amber)}
.dsec-out{margin:8px 0 0;font-size:12px;color:var(--muted)}
.dsec-next{margin:12px 0 0;padding:10px 12px;border-radius:10px;background:var(--amber-soft);
  color:var(--ink);font-size:13px;line-height:1.6}
.dsec-next b{color:var(--amber)}
.dsec.locked .dsec-next{background:var(--surface2);color:var(--muted)}
.dsec.locked .dsec-next b{color:var(--muted)}
.dsec h4{margin:16px 0 6px;font-size:14px}
.dsec p{line-height:1.7}
.dsec .scores{display:grid;grid-template-columns:1fr 1fr;gap:6px 18px;margin:12px 0;font-size:13px;color:var(--muted)}
.dsec .pre{white-space:pre-wrap;line-height:1.75;font-size:14px;color:var(--ink)}
.dsec .muted{color:var(--muted);font-size:13px;line-height:1.7}
.bom-wrap{overflow-x:auto;margin-top:10px}
.bom-table{width:100%;border-collapse:collapse;font-size:13px;min-width:460px}
.bom-table th,.bom-table td{text-align:left;padding:8px 8px;border-bottom:1px solid var(--line);vertical-align:top}
.bom-table th{color:var(--muted);font-size:12px;white-space:nowrap}
.bom-table td.num,.bom-table th.num{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.bom-table tfoot td{font-weight:800;border-bottom:0;color:var(--accent)}
.bom-table .src-note{display:block;font-size:11px;color:var(--muted);line-height:1.5;margin-top:2px}
.bom-table tr.bom-group td{background:var(--surface2);font-weight:800;color:var(--ink);font-size:12px;letter-spacing:.02em}
.bom-table tr.bom-subtotal td{font-weight:700;background:var(--bg)}
.bom-table tfoot tr.bom-opt-total td{color:var(--muted)}
.bom-copy-row{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:2px 0 4px}
.bom-copy-btn{border:1px solid var(--accent);background:var(--accent-soft);color:var(--accent);border-radius:999px;padding:6px 14px;font-size:13px;font-weight:700;cursor:pointer;min-height:34px}
.bom-copy-btn:hover{filter:brightness(1.05)}
.bom-copy-status{font-size:12px;color:var(--muted)}
.part-link{border:0;background:none;padding:0;color:var(--accent);font-weight:600;cursor:pointer;text-align:left;font-size:13px}
.part-link:hover{text-decoration:underline}
.sim-chips{display:flex;gap:8px;flex-wrap:wrap;margin:12px 0}
.fig{margin:14px 0 0}
.fig img{width:100%;border:1px solid var(--line);border-radius:12px;background:#fff;display:block}
.fig.dark img{background:#050a0c}
.fig figcaption{font-size:12px;color:var(--muted);margin-top:6px;line-height:1.6}
.fig button{border:0;background:none;padding:0;width:100%;cursor:zoom-in;display:block}
.serial{background:var(--surface2);padding:12px;border-radius:10px;overflow:auto;font-size:12px;line-height:1.65;margin:8px 0 0}
.timeline{margin:8px 0 0;padding-left:20px;line-height:1.9;font-size:14px}
.asm-steps{margin:10px 0 0;padding-left:22px}
.asm-steps li{margin-bottom:14px;line-height:1.7}
.asm-steps .img-note{display:block;font-size:12px;color:var(--muted);margin-top:2px}
.asm-steps .solder{display:block;font-size:13px;color:var(--amber);margin-top:2px}
.lock-note{margin:10px 0 0;padding:10px 12px;border-radius:10px;background:var(--surface2);
  color:var(--muted);font-size:13px;line-height:1.65}
.lightbox{position:fixed;inset:0;z-index:300;background:rgba(5,10,8,.92);display:none;
  align-items:center;justify-content:center;padding:24px;cursor:zoom-out}
.lightbox.open{display:flex}
.lightbox img{max-width:100%;max-height:100%;object-fit:contain;background:#fff;border-radius:8px}
.lightbox-close{position:absolute;top:16px;right:16px;width:42px;height:42px;border-radius:50%;
  border:1px solid rgba(255,255,255,.4);background:rgba(0,0,0,.4);color:#fff;font-size:18px;cursor:pointer}
@media (max-width:720px){
  .drawer{width:100vw}
  .drawer-head,.drawer-body{padding-left:16px;padding-right:16px}
  .drawer-nav{padding-left:16px;padding-right:16px}
  .flow-step .fout{display:none}
  .flow-step{padding:6px 8px;gap:6px}
  .flow-step .fname{font-size:13px}
  .flow-arrow{display:none}
  .dsec .scores{grid-template-columns:1fr 1fr}
}

/* 需求拆解生成器 */
.gen{background:var(--surface);border:1px solid var(--line);border-radius:var(--radius);padding:16px;box-shadow:var(--shadow);margin-top:16px}
.gen label{display:block;font-size:12px;color:var(--muted);font-weight:700;margin-bottom:6px}
.gen-row{display:flex;gap:10px;flex-wrap:wrap}
.gen-row input{flex:1;min-width:240px;min-height:44px;padding:10px 14px;border:1px solid var(--line);
  border-radius:10px;background:var(--surface);color:var(--ink);font-size:15px}
.gen-examples{display:flex;gap:7px;flex-wrap:wrap;align-items:center;margin-top:10px;font-size:13px;color:var(--muted)}
.gen-examples button{border:1px solid var(--line);background:var(--surface);color:var(--muted);border-radius:999px;
  padding:6px 11px;font-size:13px;cursor:pointer;min-height:34px;font-weight:600}
.gen-examples button:hover{border-color:var(--accent);color:var(--accent)}
.gen-out{margin-top:6px}
.gen-out:empty{display:none}
.gen-match{margin:14px 0 0;font-size:13px;color:var(--muted);line-height:1.7}
.gen-grid{display:flex;flex-wrap:wrap;gap:14px;margin-top:14px}
.gen-sec{flex:1 1 420px;min-width:0}
.gen-sec{border:1px solid var(--line);border-radius:12px;padding:14px;background:var(--bg)}
.gen-sec.wide{flex-basis:100%}
.gen-sec h3{margin:0 0 8px;font-size:15px}
.gen-sec ul,.gen-sec ol{margin:0;padding-left:20px;line-height:1.85;font-size:14px}
.gen-sec p{margin:6px 0;line-height:1.7;font-size:14px}
.gen-sec .muted{color:var(--muted);font-size:13px}
.gen-platform{font-size:17px;font-weight:800;color:var(--accent)}
.gen-steps{list-style:none;padding:0!important}
.gen-steps li{display:flex;gap:10px;padding:7px 0;border-top:1px dashed var(--line);line-height:1.65}
.gen-steps li:first-child{border-top:0}
.gen-steps .st{flex:none;font-size:11px;font-weight:800;padding:3px 9px;border-radius:999px;height:fit-content;
  background:var(--surface2);color:var(--muted);margin-top:2px}
.gen-steps li.cur .st{background:var(--amber-soft);color:var(--amber)}
.gen-preview{margin-top:14px;cursor:pointer}
.gen-preview:active{transform:scale(.995)}
.gen-modes{margin-top:12px;flex-wrap:wrap}
.gen-panel{margin-top:12px;border:1px dashed var(--line);border-radius:12px;padding:12px}
.gen-note{margin:8px 0 0;font-size:13px;color:var(--muted);line-height:1.65}
.gen-error{margin:12px 0 0;padding:10px 12px;border-radius:10px;background:var(--red-soft);color:var(--red);font-size:14px;line-height:1.65}
/* HW-WIZARD 步驟引導 + 鏈接同款 */
.hw-panel{margin-top:12px}
.hw-progress{height:6px;border-radius:999px;background:var(--surface-2,#e8ecef);overflow:hidden}
.hw-progress span{display:block;height:100%;background:var(--accent);border-radius:999px;transition:width .25s}
.hw-q{margin:10px 0 0;font-size:16px;font-weight:800}
.hw-chips{display:flex;flex-wrap:wrap;gap:7px;margin-top:10px}
.hw-chip{border:1px solid var(--line);background:var(--surface);color:var(--text);border-radius:999px;padding:8px 14px;font-size:14px;cursor:pointer;min-height:40px}
.hw-chip:hover{border-color:var(--accent);color:var(--accent)}
.hw-chip.on{background:var(--accent);border-color:var(--accent);color:#fff;font-weight:700}
.hw-free{margin-top:10px}
.hw-nav{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px;align-items:center}
.hw-btn{border:1px solid var(--line);background:var(--surface);color:var(--muted);border-radius:10px;padding:9px 16px;font-size:14px;cursor:pointer;min-height:42px}
.hw-src{display:flex;gap:12px;margin-top:12px;border:1px solid var(--line);border-radius:12px;padding:12px;background:var(--bg)}
.hw-src-img{width:120px;height:90px;object-fit:cover;border-radius:8px;flex:none}
@media (max-width:560px){.hw-src{flex-direction:column}.hw-src-img{width:100%;height:140px}}
/* ---------- 參數化外殼生成（組裝子步，靈感：Claude 3D Builds 參數化思路，自寫實現） ---------- */
.enc{margin-top:16px;border:1px solid var(--line);border-radius:12px;padding:14px;background:var(--bg);min-width:0}
.enc h4{margin-top:0}
.enc-note{margin:10px 0 0;padding:10px 12px;border-radius:10px;background:var(--surface2);color:var(--muted);font-size:13px;line-height:1.65}
.enc-sub{font-size:13px;color:var(--muted);line-height:1.7;margin:6px 0 0}
.enc-grid{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:14px;margin-top:12px}
.enc-ctl{display:grid;gap:10px;align-content:start;min-width:0}
.enc-row{display:grid;grid-template-columns:86px minmax(0,1fr) 76px;gap:8px;align-items:center;font-size:13px}
.enc-row label{color:var(--muted);font-weight:700}
.enc-row input[type=range]{width:100%;min-width:0;accent-color:var(--accent)}
.enc-row input[type=number],.enc-row select{min-height:36px;width:100%;box-sizing:border-box;padding:6px 8px;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink);font-size:14px}
.enc-row .enc-unit{grid-column:3;color:var(--muted);font-size:12px}
.enc-tol{display:grid;grid-template-columns:86px minmax(0,1fr);gap:8px;align-items:center;font-size:13px}
.enc-tol label{color:var(--muted);font-weight:700}
.enc-tol select{min-height:38px;width:100%;box-sizing:border-box;padding:6px 8px;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink);font-size:14px}
.enc-board{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.enc-board label{display:block;font-size:12px;color:var(--muted);font-weight:700;margin-bottom:4px}
.enc-board input{min-height:36px;width:100%;box-sizing:border-box;padding:6px 8px;border:1px solid var(--line);border-radius:9px;background:var(--surface);color:var(--ink);font-size:14px}
.enc-stats{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
.enc-stat{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:9px 11px;min-width:0}
.enc-stat span{display:block;font-size:11px;color:var(--muted);font-weight:700}
.enc-stat b{display:block;margin-top:2px;font-size:15px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.enc-stat small{display:block;color:var(--muted);font-size:12px;line-height:1.5;margin-top:2px}
.enc-checks{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:6px;font-size:13px;line-height:1.6}
.enc-checks li{padding:8px 10px;border-radius:9px;background:var(--surface);border:1px solid var(--line)}
.enc-checks li.warn{background:var(--amber-soft);border-color:var(--amber)}
.enc-checks li.bad{background:var(--red-soft);border-color:var(--red)}
.enc-stage{margin-top:14px;border:1px solid var(--line);border-radius:12px;background:var(--surface2);overflow:hidden}
.enc-stage canvas{display:block;width:100%;height:auto;aspect-ratio:900/600;cursor:grab;touch-action:pan-y}
.enc-stage canvas:active{cursor:grabbing}
.enc-legend{display:flex;gap:14px;flex-wrap:wrap;align-items:center;padding:8px 12px;font-size:12px;color:var(--muted);background:var(--surface);border-top:1px solid var(--line)}
.enc-dot{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px}
.enc-legend button{margin-left:auto;border:1px solid var(--line);background:var(--surface);color:var(--accent);border-radius:8px;padding:5px 10px;font-weight:700;cursor:pointer;min-height:32px}
.enc-dl{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.enc-dl button{flex:1 1 150px;min-height:42px;border-radius:10px;border:1px solid var(--accent);background:var(--accent);color:var(--accent-ink);font-weight:800;cursor:pointer;padding:8px 10px}
.enc-dl button.ghost{background:transparent;color:var(--accent)}
.enc-dl button:hover{filter:brightness(1.06)}
.enc-fine{font-size:12px;color:var(--muted);line-height:1.65;margin:10px 0 0}
@media (max-width:720px){.enc-grid{grid-template-columns:1fr}.enc-row{grid-template-columns:74px minmax(0,1fr) 68px}.enc-tol{grid-template-columns:74px minmax(0,1fr)}}

@media (max-width:720px){.gen-grid{grid-template-columns:1fr}}
@media (prefers-reduced-motion:reduce){
  .drawer,.drawer-overlay{transition:none}
  .drawer-body{scroll-behavior:auto}
}
@media (prefers-reduced-motion:reduce){
  *{transition:none!important;scroll-behavior:auto!important}
}

/* ---------- A 視覺卡（vcard- 前綴，創意庫 30 點子 + 外部項目 63 個；2026-12-23 泉拍板樣張） ---------- */
.vcard-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px}
@media (max-width:1100px){.vcard-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:760px){.vcard-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
.proj.vcard,.ext.vcard{padding:0;overflow:hidden;display:flex;flex-direction:column}
.vcard-media{position:relative;aspect-ratio:4/3;background:var(--imgbg);overflow:hidden;flex:none}
.vcard-media img{width:100%;height:100%;object-fit:cover;display:block}
.vcard-price{position:absolute;top:8px;right:8px;max-width:calc(100% - 16px);background:#065f46;color:#fff;
  font-weight:800;font-size:12.5px;line-height:1.35;padding:4px 10px;border-radius:999px;
  box-shadow:0 2px 8px rgba(6,40,32,.35);font-variant-numeric:tabular-nums;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcard-body{padding:12px 14px;display:flex;flex-direction:column;gap:7px;flex:1;min-width:0}
.vcard-title{margin:0;font-size:15.5px;font-weight:800;line-height:1.35;color:var(--ink);
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcard-meta{display:flex;align-items:center;gap:6px;min-width:0}
.vcard-tag{flex:none;max-width:44%;font-size:11px;font-weight:700;padding:3px 8px;border-radius:999px;
  background:var(--accent-soft);color:var(--accent);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcard-tag.copyleft{background:var(--amber-soft);color:var(--amber)}
.vcard-tag.noncom{background:var(--red-soft);color:var(--red)}
.vcard-tag.unknown{background:var(--surface2);color:var(--muted)}
.vcard-score{margin-left:auto;flex:none;color:#d97706;font-weight:800;font-size:13px;white-space:nowrap;
  font-variant-numeric:tabular-nums}
.vcard-score .vcard-stars{letter-spacing:1px;font-size:11.5px}
.vcard-desc{margin:0;color:var(--muted);font-size:13px;line-height:1.6;min-height:41.6px;
  display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.vcard-progress{margin-top:auto;border-top:1px solid var(--line);padding-top:9px}
.vcard-segs{display:flex;gap:4px}
.vcard-segs i{flex:1;height:4px;border-radius:2px;background:var(--surface2)}
.vcard-segs i.done{background:var(--accent)}
.vcard-segs i.current{background:#d98a1f}
.vcard-stage{display:flex;justify-content:space-between;gap:8px;align-items:baseline;margin:6px 0 0;font-size:12px}
.vcard-stage-now{min-width:0;font-weight:700;color:#b45309;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcard-stage-now .vcard-done{color:var(--accent)}
.vcard-detail{flex:none;color:var(--accent);font-weight:800}
.vcard-next{margin:2px 0 0;font-size:12px;color:var(--muted);line-height:1.5;
  white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.vcard-next b{color:var(--amber)}
@media (max-width:760px){
  .vcard-body{padding:10px 11px;gap:6px}
  .vcard-title{font-size:13.5px}
  .vcard-price{font-size:11px;padding:3px 8px;top:6px;right:6px}
  .vcard-tag{font-size:10px;padding:2px 7px}
  .vcard-score{font-size:11.5px}
  .vcard-score .vcard-stars{font-size:10px;letter-spacing:0}
  .vcard-desc{font-size:12px;min-height:38.4px}
  .vcard-stage,.vcard-next{font-size:10.5px}
}
@media (prefers-reduced-motion:reduce){.proj.vcard,.ext.vcard{transition:none}}
/* 雙 Tab 疊層修正（須在抽屜 CSS 之後）：搜索欄/流程條/篩選欄疊在 maintabs 下，滾動不穿透 */
:root{--maintabs-h:72px}
.toolbar{top:calc(var(--topbar-h) + var(--maintabs-h))}
.flowbar{top:calc(var(--topbar-h) + var(--maintabs-h))}
aside.filters{top:calc(var(--topbar-h) + var(--maintabs-h) + 11px);
  max-height:calc(100dvh - var(--topbar-h) - var(--maintabs-h) - 23px)}
h2,.anchor-sec{scroll-margin-top:calc(var(--topbar-h) + var(--maintabs-h) + var(--flowbar-h) + 14px)}
@media (max-width:720px){:root{--maintabs-h:62px}}

/* ===== 2026-12-23 敍事入口 + 交互升級（與網站同 token） ===== */
:root{--dur-micro:140ms;--dur-ui:240ms;--dur-panel:320ms;
  --ease:cubic-bezier(.32,.72,0,1);--ease-out:cubic-bezier(.22,1,.36,1);
  --ease-spring:cubic-bezier(.34,1.56,.64,1);
  --glass:rgba(251,251,253,.72);--glass-line:rgba(20,40,32,.08)}
html[data-theme="dark"]{--glass:rgba(14,19,22,.72);--glass-line:rgba(255,255,255,.09)}
.topbar,.maintabs,.toolbar,.flowbar{background:var(--glass);
  -webkit-backdrop-filter:saturate(180%) blur(16px);backdrop-filter:saturate(180%) blur(16px)}
.topbar{border-bottom-color:var(--glass-line)}
.topbar-in{transition:padding var(--dur-ui) var(--ease)}
.brand{transition:font-size var(--dur-ui) var(--ease)}
body.scrolled .topbar-in{padding-top:2px;padding-bottom:2px}
body.scrolled .brand{font-size:15px}
.maintabs{transition:padding var(--dur-ui) var(--ease)}
body.scrolled .maintabs{padding-top:6px;padding-bottom:5px}
/* 按壓反饋 */
button,.chip,.fbtn,.topbtn,.flow-step,.drawer-nav button,.hw-chip,.gen-examples button{
  transition:transform 120ms var(--ease-out),background-color var(--dur-micro) var(--ease),
  border-color var(--dur-micro) var(--ease),color var(--dur-micro) var(--ease),box-shadow var(--dur-micro) var(--ease)}
button:active,.chip:active,.fbtn:active,.topbtn:active,.flow-step:active,
.drawer-nav button:active,.hw-chip:active,.gen-examples button:active{transform:scale(.985)}
.card,.proj,.ext{transition:transform var(--dur-ui) var(--ease-out),box-shadow var(--dur-ui) var(--ease-out),border-color var(--dur-micro) var(--ease)}
.card:active,.proj[data-open-idea]:active,.proj[data-open-example]:active,.ext[data-open-external]:active{
  transform:translateY(0) scale(.985);border-color:var(--accent)}
.card:focus-visible,.proj:focus-visible,.ext:focus-visible{
  transform:translateY(-3px);box-shadow:var(--shadow-hover);border-color:var(--accent)}
.card,.proj.vcard,.ext.vcard,.dsec{content-visibility:auto;contain-intrinsic-size:auto 240px}
.layout>*{min-width:0}
main{min-width:0}
/* 敍事入口 */
.narrative{position:relative;text-align:center;padding:34px 12px 22px;border-radius:22px;margin-top:14px;
  background:radial-gradient(760px 340px at 50% -90px,rgba(14,159,143,.16),transparent 65%),
  radial-gradient(560px 300px at 88% 0,rgba(232,137,12,.10),transparent 60%),var(--surface);
  border:1px solid var(--line);box-shadow:var(--shadow);overflow:hidden}
.narrative .eyebrow{font-size:12px;font-weight:800;letter-spacing:.16em;color:var(--accent);margin:0}
.narrative h1{font-size:clamp(34px,5.4vw,56px);line-height:1.08;letter-spacing:-.025em;font-weight:800;margin:10px auto 0}
.narrative h1 .grad{background:linear-gradient(92deg,#0e9f8f,#0b5e54 55%,#d98a1f);
  -webkit-background-clip:text;background-clip:text;color:transparent}
.narrative .slogan{margin:12px auto 0;font-size:clamp(15px,2vw,18px);color:var(--muted);font-weight:600;max-width:760px}
.narrative .slogan b{color:var(--ink)}
.narrative .stats{justify-content:center;gap:10px;flex-wrap:wrap;overflow:visible;margin:20px auto 0;max-width:880px}
.narrative .stat{flex:1 1 160px;flex-direction:column;align-items:center;gap:2px;padding:14px 10px;border-radius:16px}
.narrative .stat{white-space:normal;min-width:0}
.narrative .stat span{text-align:center}
.narrative .stat b{font-size:clamp(26px,3.4vw,36px);line-height:1.1}
.narrative .stat span{font-size:12.5px}
.narrative-note{margin:12px auto 0;font-size:12.5px;color:var(--muted);max-width:820px;line-height:1.65}
.narrative-cta{display:flex;gap:12px;justify-content:center;flex-wrap:wrap;margin-top:18px}
.cta-btn{min-height:46px;padding:11px 24px;border-radius:980px;border:1px solid var(--accent);
  background:var(--accent);color:var(--accent-ink);font-weight:800;font-size:15px;cursor:pointer}
.cta-btn.ghost{background:transparent;color:var(--accent)}
.cta-btn:hover{box-shadow:var(--shadow-hover)}
.narrative-toggle{position:absolute;top:10px;right:10px;min-height:36px;padding:6px 12px;border-radius:980px;
  border:1px solid var(--line);background:var(--glass);-webkit-backdrop-filter:saturate(180%) blur(16px);
  backdrop-filter:saturate(180%) blur(16px);color:var(--muted);font-size:12.5px;font-weight:700;cursor:pointer}
.narrative-body{transition:opacity var(--dur-panel) var(--ease)}
.ohbcv{margin:20px auto 0;max-width:760px;border-radius:18px;border:1px solid var(--line);box-shadow:var(--shadow)}
/* 宣傳圖文字層（ohbcv）：底圖無字，文字 HTML 疊加，四語共用一張底圖 */
.ohbcv{position:relative;container-type:inline-size;aspect-ratio:16/9;overflow:hidden;background:#eef7f3}
.ohbcv>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;display:block}
.ohbcv-tx{position:absolute;inset:0;color:#0d2a2e;text-align:left;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
.ohbcv-brand{position:absolute;left:5.25%;top:8%;display:inline-flex;align-items:center;gap:.8cqw;background:rgba(255,255,255,.9);border:1px solid #bedcd5;border-radius:999px;padding:.85cqw 1.7cqw;font-size:1.8cqw;font-weight:600;white-space:nowrap}
.ohbcv-brand i{width:1.1cqw;height:1.1cqw;border-radius:50%;background:#0e9f8f;flex:none}
.ohbcv-title{position:absolute;left:5.25%;top:17%;margin:0;font-family:Georgia,"Songti SC","Noto Serif CJK SC",serif;font-size:4.7cqw;line-height:1.22;font-weight:800;letter-spacing:.01em}
.ohbcv-title span{display:block}
.ohbcv-title .ohbcv-t2{color:#0a786c}
.ohbcv-sub{position:absolute;left:5.4%;top:42%;margin:0;max-width:46%;font-size:1.62cqw;line-height:1.45;color:#5c7072}
.ohbcv-cards{position:absolute;left:5.25%;top:48%;width:46.25%;display:grid;grid-template-columns:repeat(3,1fr);gap:1.25cqw}
.ohbcv-card{background:rgba(255,255,255,.88);border:1px solid #c3e0d9;border-radius:1.4cqw;padding:1cqw 1.4cqw}
.ohbcv-card b{display:block;font-size:2.65cqw;line-height:1.15;color:#0a786c;font-weight:800}
.ohbcv-card span{display:block;margin-top:.35cqw;font-size:1.05cqw;line-height:1.4;color:#5c7072}
.ohbcv-stages{position:absolute;left:5.25%;top:64%;width:46.25%;background:rgba(255,255,255,.88);border:1px solid #c3e0d9;border-radius:999px;padding:1.15cqw 2.2cqw 1.7cqw}
.ohbcv-stages ol{position:relative;display:flex;list-style:none;margin:0;padding:0}
.ohbcv-stages ol::before{content:"";position:absolute;left:10%;right:10%;bottom:-.85cqw;height:.38cqw;border-radius:99px;background:#0e9f8f}
.ohbcv-stages li{flex:1;text-align:center;font-size:1.4cqw;font-weight:600;position:relative}
.ohbcv-stages li::after{content:"";position:absolute;left:50%;bottom:-1.28cqw;width:1.15cqw;height:1.15cqw;margin-left:-.58cqw;border-radius:50%;background:#0e9f8f}
.ohbcv-stages li:last-child::after{background:#f5a623;box-shadow:0 0 0 .55cqw rgba(255,205,85,.55)}
.ohbcv-bottom{position:absolute;left:5.4%;top:79.5%;margin:0;max-width:47%;font-size:1.52cqw;font-weight:600}
.ohbcv-links{position:absolute;left:5.4%;top:87%;font-size:1.4cqw;line-height:1.55;color:#5c7072}
.ohbcv-links span{display:block}
.ohbcv-frame{position:absolute;left:57.25%;top:11.3%;max-width:26%;font-size:1.48cqw;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ohbcv-pct{position:absolute;right:6.6%;top:11.3%;font-size:1.55cqw;font-weight:800;color:#0a786c}
.ohbcv-part{position:absolute;max-width:35%;font-size:1.38cqw;line-height:1.3;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ohbcv-b1{left:58.1%;top:57.6%}.ohbcv-b2{left:58.1%;top:85.3%}
@media(max-width:640px){
.ohbcv{aspect-ratio:auto;display:flex;flex-direction:column}
.ohbcv>img{position:static;order:2;height:290px;object-position:76% 50%}
.ohbcv-tx{position:static;order:1;padding:20px 20px 6px;background:linear-gradient(150deg,#dff3ec,#f4faf7 60%,#fdf3e0)}
.ohbcv-brand{position:static;font-size:13px;padding:6px 13px;gap:7px}
.ohbcv-brand i{width:9px;height:9px}
.ohbcv-title{position:static;margin-top:14px;font-size:34px}
.ohbcv-sub{position:static;margin-top:10px;max-width:none;font-size:14.5px}
.ohbcv-cards{position:static;width:auto;margin-top:16px;gap:9px}
.ohbcv-card{border-radius:13px;padding:10px 11px}
.ohbcv-card b{font-size:21px}
.ohbcv-card span{font-size:11px;margin-top:3px}
.ohbcv-stages{position:static;width:auto;margin-top:12px;padding:11px 14px 17px}
.ohbcv-stages li{font-size:13px}
.ohbcv-stages ol::before{bottom:-8px;height:3px}
.ohbcv-stages li::after{bottom:-12px;width:9px;height:9px;margin-left:-4.5px}
.ohbcv-bottom{position:static;margin-top:15px;max-width:none;font-size:14px}
.ohbcv-links{position:static;margin:8px 0 14px;font-size:12.5px;overflow-wrap:anywhere}
.ohbcv-frame,.ohbcv-pct,.ohbcv-part{display:none}
}
@media(max-width:720px){.ohbcv{margin-top:14px;border-radius:14px}}
.narrative.collapsed{padding:14px 12px 12px;text-align:left}
.narrative.collapsed h1{font-size:22px;margin-top:2px}
.narrative.collapsed .narrative-body{display:none}
.reveal{opacity:0;transform:translateY(26px);
  transition:opacity 640ms var(--ease-out),transform 640ms var(--ease-out)}
.reveal.in{opacity:1;transform:none}
.reveal.d1{transition-delay:70ms}.reveal.d2{transition-delay:140ms}.reveal.d3{transition-delay:210ms}
.en-note{display:none}
html[lang="en"] .en-note,html[lang="ja"] .en-note,html[lang="ko"] .en-note{display:block}
/* 雙 Tab 藥丸指示器 */
.maintabs{position:sticky}
.maintabs-pill{position:absolute;top:10px;bottom:8px;left:0;width:0;border-radius:14px;background:var(--accent);
  transition:left var(--dur-panel) var(--ease-spring),width var(--dur-panel) var(--ease-spring),
  top var(--dur-ui) var(--ease),bottom var(--dur-ui) var(--ease);pointer-events:none}
body.scrolled .maintabs-pill{top:6px;bottom:5px}
.maintabs button{position:relative;z-index:1;background:transparent;border-color:transparent;
  transition:color var(--dur-ui) var(--ease),transform 120ms var(--ease-out)}
.maintabs button[aria-selected="true"]{background:transparent}
.maintabs button[aria-selected="false"]:hover{color:var(--ink)}
/* 搜索清除鈕 / 空狀態 */
.search input{padding-right:42px}
.search-clear{position:absolute;right:6px;top:50%;transform:translateY(-50%);width:32px;height:32px;
  border:0;border-radius:50%;background:var(--surface2);color:var(--muted);cursor:pointer;font-size:15px;line-height:1}
.search-clear:hover{color:var(--ink)}
.search-clear:active{transform:translateY(-50%) scale(.94)}
.empty{border:1.5px dashed var(--line);border-radius:var(--radius);background:var(--surface);
  padding:34px 18px;margin-top:12px}
.empty .empty-reset{margin-top:12px;min-height:42px;padding:9px 20px;border-radius:980px;
  border:1px solid var(--accent);background:transparent;color:var(--accent);font-weight:800;cursor:pointer}
@keyframes cardIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:none}}
.card-in{animation:cardIn var(--dur-panel) var(--ease-out) both}
/* 3D 查看器淺色毛玻璃頭 + 拖動提示 + 骨架 */
.bv-head,.m3d-head{background:rgba(251,251,253,.72);color:#16211c;border-bottom:1px solid rgba(20,40,32,.1);
  -webkit-backdrop-filter:saturate(180%) blur(16px);backdrop-filter:saturate(180%) blur(16px)}
.bv-head b,.m3d-head b{color:#16211c}
.bv-head .bv-tag,.m3d-head .bv-tag{color:#0b7a6e;border-color:rgba(11,122,110,.4)}
.bv-tools button{background:rgba(255,255,255,.65);border-color:rgba(20,40,32,.18);color:#33463c}
.bv-tools button:hover,.bv-tools button[aria-pressed="true"]{border-color:#0b7a6e;color:#0b7a6e}
.m3d-stage{position:relative}
.drag-hint{position:absolute;left:50%;bottom:12px;transform:translateX(-50%);z-index:4;pointer-events:none;
  background:rgba(251,251,253,.72);color:#33463c;font-size:12px;font-weight:700;padding:6px 14px;border-radius:980px;
  -webkit-backdrop-filter:saturate(180%) blur(16px);backdrop-filter:saturate(180%) blur(16px);
  border:1px solid rgba(20,40,32,.1);white-space:nowrap}
.bv-loading{flex-direction:column;gap:14px}
.bv-skel{width:min(430px,86%);aspect-ratio:1.55;border-radius:14px;
  background:linear-gradient(100deg,rgba(255,255,255,.08) 40%,rgba(255,255,255,.22) 50%,rgba(255,255,255,.08) 60%);
  background-size:200% 100%;animation:ifload-sh 1.4s infinite}
/* 嚮導方向動畫 */
@keyframes hwNext{from{opacity:0;transform:translateX(26px)}to{opacity:1;transform:none}}
@keyframes hwPrev{from{opacity:0;transform:translateX(-26px)}to{opacity:1;transform:none}}
.hw-anim-next{animation:hwNext var(--dur-panel) var(--ease-out)}
.hw-anim-prev{animation:hwPrev var(--dur-panel) var(--ease-out)}
/* toast + 回頂 */
.ohb-toast{position:fixed;left:50%;bottom:28px;transform:translate(-50%,16px);z-index:400;opacity:0;
  background:rgba(22,33,28,.88);color:#fff;font-size:14px;font-weight:700;padding:11px 20px;border-radius:980px;
  -webkit-backdrop-filter:saturate(180%) blur(16px);backdrop-filter:saturate(180%) blur(16px);
  box-shadow:0 12px 32px rgba(0,0,0,.28);transition:opacity var(--dur-ui) var(--ease-out),transform var(--dur-ui) var(--ease-out);
  pointer-events:none;max-width:92vw;text-align:center}
.ohb-toast.show{opacity:1;transform:translate(-50%,0)}
.backtop{position:fixed;right:18px;bottom:22px;z-index:390;width:46px;height:46px;border-radius:50%;
  border:1px solid var(--glass-line);background:var(--glass);color:var(--accent);font-size:19px;font-weight:800;
  cursor:pointer;opacity:0;pointer-events:none;transform:translateY(10px);
  -webkit-backdrop-filter:saturate(180%) blur(16px);backdrop-filter:saturate(180%) blur(16px);
  box-shadow:var(--shadow-hover);transition:opacity var(--dur-ui) var(--ease-out),transform var(--dur-ui) var(--ease-out)}
.backtop.show{opacity:1;pointer-events:auto;transform:none}
/* 抽屜 backdrop blur + 移動右抽屜 grabber */
.drawer-overlay{background:rgba(10,20,16,.42);
  -webkit-backdrop-filter:blur(6px);backdrop-filter:blur(6px);
  transition:opacity var(--dur-panel) var(--ease)}
.drawer{transition:transform var(--dur-panel) var(--ease)}
@media (max-width:720px){
  .drawer{width:min(92vw,640px);border-radius:18px 0 0 18px}
  .drawer::before{content:"";position:absolute;top:7px;left:50%;transform:translateX(-50%);
    width:44px;height:5px;border-radius:99px;background:var(--line);z-index:2}
  .drawer-head{padding-top:22px}
  .narrative{padding:26px 12px 18px}
  .narrative h1{font-size:40px}
  .narrative .stat{flex-basis:calc(50% - 6px)}
  .cta-btn{flex:1 1 140px}
}
@media (pointer:coarse){
  .chip,.fbtn{min-height:40px;padding-top:9px;padding-bottom:9px}
  .seg button{min-height:36px;padding-top:8px;padding-bottom:8px}
  .drawer-nav button,.gen-examples button,.hw-chip{min-height:42px}
  .btn3d{min-height:40px;padding:9px 14px}
}

/* ===== 移動端適配批（360/390/430 驗收） ===== */
.topbar-in{padding-left:max(18px,env(safe-area-inset-left));padding-right:max(18px,env(safe-area-inset-right))}
.backtop{bottom:calc(22px + env(safe-area-inset-bottom));right:calc(18px + env(safe-area-inset-right))}
.ohb-toast{bottom:calc(28px + env(safe-area-inset-bottom))}
.narrative-toggle{min-height:40px}
.drawer-close{width:42px;height:42px}
.search-clear{width:40px;height:40px;right:2px}
@media (max-width:720px){
  /* 抽屜全寬 + 安全區 */
  .drawer{width:100vw;border-radius:0}
  .drawer-head{padding-top:calc(22px + env(safe-area-inset-top))}
  .drawer-body{padding-bottom:calc(40px + env(safe-area-inset-bottom))}
  /* 頂欄一屏放下：隱藏一鍵部署（頁腳/GitHub 仍可達），不再橫滾 */
  .topbar-in{flex-wrap:nowrap;overflow:visible;gap:5px;
    padding-left:max(12px,env(safe-area-inset-left));padding-right:max(12px,env(safe-area-inset-right))}
  .deploy{display:none}
  .brand{font-size:15px}
  .topbtn{padding:8px;min-height:40px;font-size:13px}
  .seg button{padding:5px 8px;font-size:12px;min-height:40px}
  #ohbLangBtn{min-height:40px;padding:8px 9px}
  select#ohbLangBtn{max-width:84px;padding:8px 4px;font-size:13px}
  .topbar-in{gap:5px}.brand{font-size:14px}.topbtn{padding:8px 6px}
  .seg button{padding:5px 5px;font-size:11px}
  .toolbar{flex-wrap:wrap}.toolbar .search{flex:1 1 150px}
  .narrative .stat span{overflow-wrap:anywhere}
  html[lang="ja"] select#ohbLangBtn{max-width:76px}
  html[lang="ja"] .seg button{padding:5px 4px;font-size:10.5px}html[lang="ja"] .brand{font-size:13px}
  .wrap{padding-left:max(12px,env(safe-area-inset-left));padding-right:max(12px,env(safe-area-inset-right))}
  /* 敍事緊湊：一屏內見 Tab */
  .narrative{padding:20px 12px 16px;margin-top:10px}
  .narrative h1{font-size:clamp(30px,10.2vw,40px);margin-top:6px;white-space:nowrap}
  html[lang="en"] .narrative h1,html[lang="ja"] .narrative h1,html[lang="ko"] .narrative h1{font-size:clamp(28px,8.8vw,37px);white-space:normal;text-wrap:balance}
  html[lang="en"] .narrative.collapsed h1,html[lang="ja"] .narrative.collapsed h1,html[lang="ko"] .narrative.collapsed h1{font-size:19px;padding-right:86px}
  html[lang="en"] .narrative .eyebrow,html[lang="ja"] .narrative .eyebrow,html[lang="ko"] .narrative .eyebrow{font-size:11.5px;letter-spacing:.08em;padding:0 72px 0 0}
  .narrative .slogan{font-size:14.5px;margin-top:8px;line-height:1.55}
  .narrative .stats{margin-top:14px;gap:8px}
  .narrative .stat{padding:10px 6px}
  .narrative .stat b{font-size:25px}
  .narrative .stat span{font-size:11.5px;line-height:1.4}
  .narrative-note{font-size:12px;margin-top:10px}
  .narrative-cta{margin-top:14px;gap:10px}
  .cta-btn{min-height:46px;padding:10px 12px;font-size:14.5px;white-space:nowrap}
  .maintabs button{min-height:46px}
  /* 熱區 ≥40 */
  .chip,.fbtn,.drawer-nav button,.gen-examples button,.btn3d,.hw-btn{min-height:40px}
  .hw-chip{min-height:42px}
  .search input,.toolbar select{min-height:44px}
  .toolbar{gap:6px;overflow:visible}
  .search{min-width:100px}
  .search input{font-size:14px;padding-left:34px}
  .toolbar select{max-width:86px;padding:8px 4px;font-size:13px}
  .filter-toggle{padding:8px}
  /* vcard meta 不溢出、圖片不裁關鍵內容 */
  .vcard-meta{flex-wrap:wrap}
  .vcard-tag{max-width:42%}
  .vcard-media img{object-fit:contain;background:var(--imgbg)}
  /* BYOK 面板移動可用 */
  .gen-panel .gen-row input,.gen-panel .gen-row select{flex:1 1 100%!important;min-width:0;min-height:44px}
  .gen-row select{min-height:44px}
  .gen-modes{max-width:100%}
  /* 流程條不擠爆 */
  .flow-step{padding:6px 4px;gap:4px}
  .flow-step .fcount{display:none}
  .flow-step .fno{display:none}
  .flow-step{justify-content:center}
  .flow-step .fname{font-size:12.5px;text-align:center}
  /* 五段進度表橫向滾動容器兜底，頁面零溢出 */
  .simtable{display:block;overflow-x:auto;-webkit-overflow-scrolling:touch}
  .simtable th,.simtable td{min-width:104px}
  .simtable th:first-child,.simtable td:first-child{min-width:148px}
}
@media (prefers-reduced-motion:reduce){
  .reveal{opacity:1;transform:none}
  .card-in,.hw-anim-next,.hw-anim-prev,.bv-skel{animation:none}
  .maintabs-pill,.ohb-toast,.backtop{transition:none}
}
</style>
<link rel="stylesheet" href="assets/cockpit/cockpit.css">
</head>
<body>
<div class="topbar"><div class="topbar-in">
  <a class="brand" href="#" aria-label="FabHarbor · 智造港"><img class="brand-logo brand-logo-light" src="assets/brand/logo.svg" alt="FabHarbor · 智造港"><img class="brand-logo brand-logo-dark" src="assets/brand/logo-dark.svg" alt="FabHarbor · 智造港"></a>
  <nav class="topnav" aria-label="頁面導航">
    <a href="#parts-sec-title">BOM 價格冊</a><a href="#gen-sec">需求拆解</a><a href="#ideas-sec">創意庫</a><a href="#examples-sec">整機 BOM</a><a href="#external-sec">DIY 項目</a><a href="#sim-sec">買前驗證</a><a href="lab.html">動手實驗室</a><a href="esp.html">ESP 工程課</a>
  </nav>
  <div class="seg" role="group" aria-label="主題切換">
    <button type="button" data-theme-btn="light" aria-pressed="false">淺色</button>
    <button type="button" data-theme-btn="dark" aria-pressed="false">深色</button>
    <button type="button" data-theme-btn="system" aria-pressed="false">跟隨系統</button>
  </div>
</div></div>

<div class="wrap">
<header class="narrative" id="narrative">
  <button type="button" class="narrative-toggle" id="narrativeToggle" aria-expanded="true" aria-controls="narrativeBody">收起</button>
  <p class="eyebrow reveal">FabHarbor · 智造港</p>
  <h1 class="reveal d1">由一粒元器件，<span class="grad">到一座智慧工廠。</span></h1>
  <div class="narrative-body" id="narrativeBody">
    <p class="slogan reveal d2" id="sub"></p>
    <p class="narrative-note mission-note reveal d2">以前做硬件，要查價格、選芯片、畫板子，錯一步就白花錢，想法大多停在想法。現在 AI 能拆需求、挑零件、算總價，買之前先跑仿真。剩下的，就是動手組裝。</p>
    <figure class="ohbcv reveal d2"><img id="ohbCoverImg" src="assets/brand/hero.svg" alt="FabHarbor · 智造港：由一粒元器件，到一座智慧工廠" loading="eager"></figure>
    <div class="stats reveal d2" id="stats"></div>
    <p class="narrative-note reveal d3" id="narrativeNote"></p>
    <p class="narrative-note en-note">EN: UI is translated; some part notes remain in Chinese (not fully translated yet).</p>
    <div class="narrative-cta reveal d3">
      <button type="button" class="cta-btn" data-cta-tab="bom">先算錢，再下單</button>
      <button type="button" class="cta-btn ghost" data-cta-tab="pipeline">拆一個想法看看 →</button>
    </div>
  </div>
</header>

<div class="maintabs" role="tablist" aria-label="主視圖切換"><span class="maintabs-pill" aria-hidden="true"></span>
  <button type="button" role="tab" data-main-tab="bom" aria-selected="true">BOM 價格冊<small>1215+ 項零件帶圖帶價 · 整機 BOM · 零件 3D</small></button>
  <button type="button" role="tab" data-main-tab="pipeline" aria-selected="false" tabindex="-1">AI 硬件創意流水線<small>創意 → 仿真 → 採購 → 組裝 → 成品</small></button>
  <button type="button" role="tab" data-main-tab="pcb" aria-selected="false" tabindex="-1">PCB 下單前檢查卡<small>14 問 · 只回「沒問題」的打回</small></button>
</div>
<p class="lab-entry" style="margin:10px 0 0"><a href="lab.html" style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;border:1px solid var(--line);border-radius:14px;background:var(--surface);color:inherit;text-decoration:none"><span><b>🔬 動手實驗室</b><span style="color:var(--muted)"> · 20 個小實驗，改一個變量，看數字和 3D 一起變（獨立頁面）</span></span><b style="color:var(--accent)">進實驗室 →</b></a></p>
<p class="esp-entry" style="margin:10px 0 0"><a href="esp.html" style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:12px 16px;border:1px solid var(--line);border-radius:14px;background:var(--surface);color:inherit;text-decoration:none"><span><b>ESP 工程課</b><span style="color:var(--muted)"> · 七篇 19 課 · ESP32 工程體系（獨立頁面）</span></span><b style="color:var(--accent)">進課程 →</b></a></p>
<section id="panel-bom" role="tabpanel" aria-label="BOM 價格冊">
<h2 id="parts-sec-title"><span class="stage-eyebrow">階段 3 · 採購</span>BOM 價格冊</h2>
<div class="layout" id="parts-sec">
  <aside class="filters" id="filters" aria-label="零件篩選">
    <h3>價格區間</h3>
    <div class="chips" id="priceChips"></div>
    <h3>分組</h3>
    <div id="groupList"></div>
    <h3>價格狀態</h3>
    <div class="chips">
      <button type="button" class="chip" id="verOnly" aria-pressed="false">只看淘寶實核</button>
      <button type="button" class="chip" id="pricedOnly" aria-pressed="false">只看有價</button>
    </div>
    <button type="button" class="clearbtn" id="clearFilters">清除全部篩選</button>
  </aside>

  <main>
    <div class="toolbar">
      <button type="button" class="topbtn filter-toggle" id="filterToggle" aria-expanded="false" aria-controls="filters">篩選</button>
      <div class="search">
        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-3.8-3.8"/></svg>
        <input id="q" type="search" placeholder="搜索零件：ESP32 / 麥克風 / 舵機 / 杜邦線…" aria-label="搜索零件">
        <button type="button" class="search-clear" id="qClear" aria-label="清除搜索" hidden>✕</button>
      </div>
      <select id="sort" aria-label="排序方式">
        <option value="default">默認排序</option>
        <option value="low">價格低 → 高</option>
        <option value="high">價格高 → 低</option>
        <option value="name">按名稱</option>
      </select>
      <div class="seg" role="group" aria-label="視圖切換">
        <button type="button" data-view-btn="grid" aria-pressed="true">網格</button>
        <button type="button" data-view-btn="list" aria-pressed="false">列表</button>
      </div>
    </div>
    <p class="count" id="count" role="status" aria-live="polite"></p>
    <div class="grid" id="parts"></div>
    <div class="empty" id="empty" hidden>沒有符合的零件，試試清除篩選或換個關鍵詞。<br><button type="button" class="empty-reset" id="emptyReset">重置篩選</button></div>
  </main>
</div>

<h2 id="examples-sec"><span class="stage-eyebrow">階段 3 · 採購</span>整機項目示例（BOM 合計）</h2>
<p class="sub">用上面零件能拼的 AI 硬件項目，按 BOM 合計從便宜到貴。合計只算已計價項，待核實項單獨標註，不編價。點擊卡片打開對應點子的五段詳情；未仿真通過的點子不進採購清單（見<a href="#sim-sec">買前驗證流程</a>）。</p>
<div class="pgrid" id="examples" style="margin-top:16px"></div>

</section>
<section id="panel-pipeline" role="tabpanel" aria-label="AI 硬件創意流水線" hidden>
<nav class="flowbar" aria-label="五段工作流"><div class="flowbar-in">
  <a class="flow-step" href="#ideas-sec"><span class="fno">1</span><span class="ftxt"><span class="fname">創意</span><span class="fout">點子 + 方案與 BOM 草案</span></span><span class="fcount">25</span></a><span class="flow-arrow">→</span>
  <a class="flow-step" href="#sim-sec"><span class="fno">2</span><span class="ftxt"><span class="fname">仿真驗證</span><span class="fout">iterx 產物與接線圖 · 採購閘門</span></span><span class="fcount">1/25</span></a><span class="flow-arrow">→</span>
  <a class="flow-step" href="#parts-sec-title"><span class="fno">3</span><span class="ftxt"><span class="fname">採購</span><span class="fout">價格冊核價 + BOM 合計</span></span><span class="fcount">1</span></a><span class="flow-arrow">→</span>
  <a class="flow-step" href="#asm-sec"><span class="fno">4</span><span class="ftxt"><span class="fname">組裝</span><span class="fout">步驟 + 配圖 + 焊接注意</span></span><span class="fcount">0</span></a><span class="flow-arrow">→</span>
  <a class="flow-step" href="#finished-sec"><span class="fno">5</span><span class="ftxt"><span class="fname">成品</span><span class="fout">點亮驗收記錄</span></span><span class="fcount">0</span></a>
</div></nav>

<h2 id="gen-sec"><span class="stage-eyebrow">階段 1 · 創意</span>描述想法，拆出實現方案</h2>
<p class="sub">用一句話描述想做的東西，拆成功能需求、推薦平台、關鍵零件與五段實現步驟。默認本地規則拆解（關鍵詞匹配，不調用模型、不保存輸入）；也可填自己的 API Key 直連 AI（Grok / DeepSeek / OpenAI / 通義千問 / 智譜 / Kimi / 自定義 OpenAI 兼容端點，Key 只存本機瀏覽器）。工作台版為 AI 拆解（Skill: hardware-idea-decompose），可入庫存檔、跑仿真。</p>
<div class="gen" id="ideaGen">
  <label for="genInput">你的想法</label>
  <div class="gen-row">
    <input id="genInput" type="text" maxlength="120" placeholder="如：想做個陽台自動認鳥的 / 桌面語音助手 / 温濕度監測提醒">
    <button type="button" class="sparkbtn" id="genGo">拆解需求</button>
  </div>
  <div class="gen-modes seg" role="group" aria-label="拆解方式">
    <button type="button" data-gen-mode="local" aria-pressed="true">本地規則（默認）</button>
    <button type="button" data-gen-mode="byok" aria-pressed="false">我的 API Key</button>
    <button type="button" data-gen-mode="server" aria-pressed="false">網站 AI（預留）</button>
  </div>
  <div class="gen-panel" id="genPanelByok" hidden>
    <label for="genProvider">AI 廠商（主流 OpenAI 兼容接口都可接入）</label>
    <div class="gen-row">
      <select id="genProvider" aria-label="AI 廠商" style="flex:0 1 190px;min-width:150px">
        <option value="xai">Grok（xAI）</option>
        <option value="deepseek">DeepSeek</option>
        <option value="openai">OpenAI</option>
        <option value="qwen">通義千問（阿里雲百鍊）</option>
        <option value="zhipu">智譜 GLM</option>
        <option value="kimi">月之暗面 Kimi</option>
        <option value="custom">自定義 OpenAI 兼容端點</option>
      </select>
      <input id="genBaseUrl" type="url" aria-label="接口地址 base_url" placeholder="https://api.example.com/v1" style="flex:1 1 220px;min-width:180px">
      <input id="genModel" type="text" aria-label="模型名" placeholder="模型名" style="flex:0 1 170px;min-width:120px">
    </div>
    <label for="genKey">API Key</label>
    <div class="gen-row">
      <input id="genKey" type="password" autocomplete="off" placeholder="粘貼你的 API Key（只存本機瀏覽器）">
      <button type="button" class="sparkbtn ghost" id="genKeySave">保存到本機</button>
      <button type="button" class="sparkbtn ghost" id="genKeyClear">清除</button>
    </div>
    <p class="gen-note" id="genKeyStatus"></p>
    <p class="gen-note" id="genProviderNote"></p>
    <p class="gen-note">安全説明：Key 只保存在你本機瀏覽器的 localStorage，拆解時由瀏覽器直連所選廠商 API，不上傳本站服務器；本站不寫死任何 Key。公共電腦請勿保存，用完點「清除」。未配置 Key 時默認本地規則拆解；AI 調用失敗會自動降級本地規則並明示。</p>
  </div>
  <div class="gen-panel" id="genPanelServer" hidden>
    <p class="gen-note" id="genServerStatus">網站 AI 為預留檔：默認未啓用。站長在服務器安全配置 Key 並設置同源中轉接口後啓用，前端不出現 Key；啓用前請用本地規則，或切到「我的 API Key」填自己的 Key。</p>
  </div>
  <p class="gen-error" id="genError" role="alert" hidden></p>
  <div class="gen-examples">示例：
    <button type="button" data-gen-example="想做個陽台自動認鳥的">陽台自動認鳥</button>
    <button type="button" data-gen-example="做個桌面語音助手，能聊天帶屏幕">桌面語音助手</button>
    <button type="button" data-gen-example="温濕度監測，太乾了提醒我">温濕度監測提醒</button>
    <button type="button" data-gen-example="陽台植物自動澆水，土壤幹了澆">植物自動澆水</button>
    <button type="button" data-gen-example="門口手勢識別門禁">手勢門禁</button>
  </div>
  <div class="gen-out" id="genOut" aria-live="polite"></div>
</div>

<h2 id="spark-sec"><span class="stage-eyebrow">階段 1 · 創意</span>火花碰撞器</h2>
<p class="sub">平台 × AI 能力 × 場景，三槽組合撞靈感——與工作台同詞表。命中創意庫已有組合直接展示對應點子；未命中生成草稿骨架（公開版本地模板生成，不調用模型、不保存；工作台版可由 AI 展開成完整點子併入庫存檔）。</p>
<div class="spark" id="spark">
  <div class="spark-slots">
    <div class="spark-slot"><label for="slotPlatform">平台</label><select id="slotPlatform"></select></div>
    <div class="spark-slot"><label for="slotAi">AI 能力</label><select id="slotAi"></select></div>
    <div class="spark-slot"><label for="slotScene">場景</label><select id="slotScene"></select></div>
  </div>
  <div class="spark-actions">
    <button type="button" class="sparkbtn" id="sparkRoll">🎲 隨機撞一下</button>
    <button type="button" class="sparkbtn ghost" id="sparkGo">用這個組合生成草稿</button>
  </div>
  <div class="spark-out" id="sparkOut" aria-live="polite"></div>
</div>

<h2 id="ideas-sec"><span class="stage-eyebrow">階段 1 · 創意</span>創意庫（30 個點子全量）</h2>
<p class="sub">按五段工作流推進：點子先過仿真閘門，再採購、組裝、成品。按段位篩選看卡在哪一步；點擊卡片打開項目詳情，按五段查看方案、仿真產物、BOM、組裝與風險。</p>
<div class="idea-filters" id="ideaFilters" role="group" aria-label="按段位篩選點子"></div>
<div class="vcard-grid" id="ideas" style="margin-top:12px"></div>
<p class="empty" id="ideaFilterEmpty" hidden></p>

<h2 id="external-sec">外部 AI 硬件 DIY 項目索引</h2>
<p class="sub">已核實的開源項目：真實鏈接、許可證、難度與所用本倉零件。標註非商用的項目只能自用/學習；GPL 類項目產品化注意傳染性。</p>
<div id="external"></div>

<h2 id="sim-sec"><span class="stage-eyebrow">階段 2 · 仿真驗證</span>五段流程：創意 → 仿真 → 採購 → 組裝 → 成品</h2>
<p class="sub" id="sim-principle"></p>
<div class="flow" id="sim-flow"></div>
<div class="gate">🚧 採購閘門：<b>未仿真通過的點子不進採購清單</b>。仿真驗邏輯與接線，驗不了音質、功耗、WiFi 穩定性——實物到手再測，別拿仿真通過當整機通過。</div>
<h3 style="margin-top:26px">30 個點子五段進度全量</h3>
<table class="simtable"><thead><tr><th>點子</th><th>五段進度</th><th>仿真狀態</th><th>結果</th></tr></thead><tbody id="sim-status"></tbody></table>
<h3 id="asm-sec" class="anchor-sec" style="margin-top:26px"><span class="stage-eyebrow">階段 4 · 組裝</span>組裝指導模板（步驟+圖片，含焊接）</h3>
<p class="sub" id="asm-note"></p>
<div class="flow" id="asm-steps"></div>
<h3 id="finished-sec" class="anchor-sec" style="margin-top:26px"><span class="stage-eyebrow">階段 5 · 成品</span>成品記錄</h3>
<div id="finishedList"></div>
<p class="sub" style="margin-top:10px">狀態口徑：未驗證 → 已建項目 → 編譯通過 → 仿真通過。INMP441 / MAX98357 目錄有件可錄入，查不到的裸模塊用虛擬件自定義針腳。仿真由 iterx 驅動（Apache-2.0，github.com/iterxlab/iterx-cli）。</p>

</section>

<section id="panel-pcb" role="tabpanel" aria-label="PCB 下單前檢查卡" hidden>
<div id="pcbchk-root" class="pcbchk-page"></div>
</section>

<footer>
  <p>數據口徑：淘寶實核價為登錄淘寶逐項核得的常見成交區間；其餘為公開參考價並標註來源與檢索日期；查不到可信價格的標「價格待核實」，不編價。核心 100 項另有 Amazon.com 美元價（2026-12-23 核，人民幣按匯率 7.15 折算，多件裝註明換算口徑），其餘標「Amazon 價待補」；BOM 預估單默認國內價口徑，Amazon 價為海外採購參考。價格隨促銷與規格浮動，下單前請到商品頁複核。</p>
  <p>圖片為第三方產品圖，僅作零件識別示意，不在 MIT 許可範圍內，來源見倉庫 CREDITS.md，權利人可要求移除。</p>
  <p>© FabHarbor · 智造港 · 代碼基於 MIT 授權的 open-hardware-bom 獨立改造，詳見 LICENSE 與 CREDITS.md。</p>
</footer>
</div>

<script>
const DATA = __DATA__;
const parts = DATA.parts, examples = DATA.examples, external = DATA.external, sim = DATA.sim || {flow:[],statuses:[]};
const ideas = (DATA.ideasDoc||{}).ideas || [], sparkVocab = (DATA.ideasDoc||{}).sparkCollider || {}, simRecords = (DATA.ideasDoc||{}).simRecords || [];
const partBySlug = Object.fromEntries(parts.map(p => [p.slug, p]));
const $ = id => document.getElementById(id);
const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const T2S_MAP = {"並":"并","乾":"干","亂":"乱","亞":"亚","佈":"布","佔":"占","併":"并","來":"来","係":"系","倉":"仓","個":"个","們":"们","側":"侧","備":"备","傳":"传","傷":"伤","傾":"倾","僅":"仅","價":"价","儀":"仪","儘":"尽","優":"优","儲":"储","內":"内","兩":"两","冊":"册","凍":"冻","別":"别","刪":"删","則":"则","剝":"剥","剎":"刹","剛":"刚","創":"创","勁":"劲","動":"动","務":"务","勢":"势","匯":"汇","區":"区","參":"参","問":"问","啓":"启","單":"单","嘯":"啸","噴":"喷","嚮":"向","嚴":"严","國":"国","圍":"围","圓":"圆","圖":"图","執":"执","報":"报","場":"场","塊":"块","墊":"垫","塵":"尘","壓":"压","壞":"坏","壽":"寿","夠":"够","學":"学","實":"实","審":"审","寫":"写","寬":"宽","寵":"宠","寶":"宝","將":"将","專":"专","尋":"寻","對":"对","導":"导","屜":"屉","層":"层","屬":"属","峯":"峰","島":"岛","帶":"带","幀":"帧","幣":"币","幫":"帮","幹":"干","幾":"几","庫":"库","廠":"厂","廢":"废","張":"张","強":"强","彈":"弹","彎":"弯","彙":"汇","後":"后","徑":"径","從":"从","復":"复","態":"态","慣":"惯","憑":"凭","憶":"忆","應":"应","懶":"懒","懸":"悬","拋":"抛","捨":"舍","捲":"卷","掃":"扫","掛":"挂","採":"采","揚":"扬","換":"换","損":"损","搖":"摇","搶":"抢","撐":"撑","撲":"扑","擇":"择","擊":"击","擋":"挡","據":"据","擠":"挤","擬":"拟","擰":"拧","擴":"扩","擺":"摆","擾":"扰","攔":"拦","攜":"携","攝":"摄","攢":"攒","敗":"败","數":"数","斷":"断","於":"于","昇":"升","時":"时","暈":"晕","暫":"暂","書":"书","會":"会","東":"东","桿":"杆","條":"条","棄":"弃","業":"业","極":"极","構":"构","槍":"枪","樂":"乐","標":"标","樣":"样","樹":"树","橋":"桥","機":"机","橫":"横","檔":"档","檢":"检","櫃":"柜","欄":"栏","權":"权","歐":"欧","歸":"归","殘":"残","殼":"壳","氣":"气","決":"决","沒":"没","況":"况","淺":"浅","淨":"净","涼":"凉","減":"减","測":"测","湊":"凑","溫":"温","準":"准","滯":"滞","滾":"滚","滿":"满","漲":"涨","澆":"浇","潔":"洁","濁":"浊","濕":"湿","濾":"滤","瀏":"浏","為":"为","無":"无","煙":"烟","熱":"热","燈":"灯","燒":"烧","燙":"烫","營":"营","燬":"毁","爍":"烁","爾":"尔","牀":"床","牆":"墙","牽":"牵","犧":"牺","狀":"状","獨":"独","現":"现","環":"环","產":"产","畫":"画","異":"异","當":"当","疊":"叠","療":"疗","發":"发","盞":"盏","監":"监","盤":"盘","確":"确","碼":"码","磚":"砖","礎":"础","礙":"碍","鹼":"碱","禮":"礼","種":"种","稱":"称","積":"积","穩":"稳","窩":"窝","筆":"笔","節":"节","範":"范","篩":"筛","簡":"简","簾":"帘","籤":"签","約":"约","紅":"红","紋":"纹","納":"纳","紐":"纽","純":"纯","紙":"纸","級":"级","紮":"扎","細":"细","紹":"绍","組":"组","結":"结","絕":"绝","絡":"络","給":"给","絨":"绒","統":"统","絲":"丝","經":"经","綜":"综","綠":"绿","維":"维","網":"网","綴":"缀","緊":"紧","緒":"绪","線":"线","緣":"缘","編":"编","緩":"缓","練":"练","縫":"缝","縮":"缩","縱":"纵","總":"总","繞":"绕","繪":"绘","繼":"继","續":"续","纏":"缠","纜":"缆","義":"义","習":"习","翹":"翘","聖":"圣","聞":"闻","聯":"联","聲":"声","聽":"听","脈":"脉","腦":"脑","腳":"脚","膠":"胶","臨":"临","與":"与","舉":"举","舊":"旧","萬":"万","葉":"叶","蓋":"盖","薦":"荐","藍":"蓝","藝":"艺","藥":"药","螢":"荧","處":"处","虛":"虚","號":"号","蝕":"蚀","衛":"卫","術":"术","衝":"冲","裏":"里","補":"补","裝":"装","錶":"表","製":"制","複":"复","見":"见","規":"规","視":"视","覺":"觉","覽":"览","觀":"观","觸":"触","訂":"订","計":"计","託":"托","記":"记","訣":"诀","設":"设","許":"许","診":"诊","註":"注","証":"证","評":"评","詞":"词","詢":"询","試":"试","話":"话","該":"该","詳":"详","誌":"志","認":"认","誕":"诞","語":"语","誤":"误","説":"说","誰":"谁","調":"调","談":"谈","請":"请","論":"论","證":"证","識":"识","譜":"谱","譯":"译","議":"议","護":"护","讀":"读","變":"变","讓":"让","豎":"竖","貓":"猫","負":"负","貨":"货","貫":"贯","貴":"贵","買":"买","費":"费","貼":"贴","賦":"赋","質":"质","賬":"账","購":"购","車":"车","軌":"轨","軟":"软","軸":"轴","較":"较","載":"载","輔":"辅","輕":"轻","輝":"辉","輪":"轮","輯":"辑","輸":"输","輻":"辐","轉":"转","辦":"办","農":"农","迴":"回","這":"这","連":"连","週":"周","進":"进","跡":"迹","運":"运","過":"过","達":"达","違":"违","遙":"遥","遜":"逊","遠":"远","適":"适","遲":"迟","遷":"迁","選":"选","遺":"遗","還":"还","邊":"边","邏":"逻","郵":"邮","鄰":"邻","醫":"医","釋":"释","針":"针","釘":"钉","鈕":"钮","鈴":"铃","鉗":"钳","鉛":"铅","銅":"铜","鋁":"铝","銘":"铭","銀":"银","銷":"销","鋪":"铺","鋰":"锂","錄":"录","錐":"锥","錢":"钱","錨":"锚","錫":"锡","錯":"错","録":"录","鋼":"钢","鍊":"炼","鍵":"键","鎖":"锁","鏈":"链","鏡":"镜","鐘":"钟","鐵":"铁","鑑":"鉴","鑰":"钥","鐳":"镭","鑷":"镊","長":"长","門":"门","閃":"闪","閉":"闭","開":"开","閒":"闲","間":"间","閱":"阅","閘":"闸","閥":"阀","閾":"阈","關":"关","陣":"阵","陰":"阴","陽":"阳","階":"阶","際":"际","隨":"随","險":"险","隱":"隐","隻":"只","雙":"双","雜":"杂","離":"离","難":"难","雲":"云","電":"电","霧":"雾","靈":"灵","靜":"静","韓":"韩","響":"响","頁":"页","頂":"顶","項":"项","順":"顺","須":"须","預":"预","頭":"头","頸":"颈","頻":"频","顆":"颗","題":"题","額":"额","類":"类","顯":"显","風":"风","飄":"飘","飽":"饱","飾":"饰","餘":"余","饋":"馈","馬":"马","驅":"驱","驗":"验","驟":"骤","體":"体","鬆":"松","鳥":"鸟","鳴":"鸣","麥":"麦","麵":"面","麼":"么","黃":"黄","點":"点","齊":"齐","齒":"齿"}; const toSimp = s => String(s ?? "").replace(/[\u4e00-\u9fff]/g, ch => T2S_MAP[ch] || ch);
const money = v => "¥" + (Number.isInteger(v) ? v.toLocaleString() : v.toFixed(2));
const priceText = p => p.priceLow == null ? "價格待核實" :
  (money(p.priceLow) === money(p.priceHigh) ? money(p.priceLow)
   : money(p.priceLow) + "–" + money(p.priceHigh));
const GROUP_LABEL = {"暂缓（贵，先不碰）": "貴檔精選", "暫緩（貴，先不碰）": "貴檔精選"};
const groupLabel = g => GROUP_LABEL[g] || g;

/* ---------- 頭部統計（動態數字） ---------- */
const priced = parts.filter(p => p.priceLow != null);
$("sub").textContent =
  `由一粒元器件，到一座智慧工廠。先算賬，再驗證，後動手。`;
$("stats").innerHTML = [
  [parts.length, "項零件都有實拍圖，有開源文檔依據的才做 3D"], [priced.length, "項，價格我查到了"],
  [`${ideas.length}+${external.length}`, "我攢的點子 + 別人的項目"], ["5 段", "從想法到做完"]
].map(([n,t]) => `<div class="stat"><b>${n}</b><span>${t}</span></div>`).join("");
$("narrativeNote").textContent =
  `${parts.filter(p=>p.priceLow==null).length} 項沒查到，標了待核實，沒編。核心 100 項又查了亞馬遜美元價，查到 89 項。` +
  `桌面 AI 助手整機預估 ¥74.38 起。拆想法：一句話、7 步問答、粘鏈接。想用 AI 拆，填自己的 Key，只存在你瀏覽器裏。整套開源，MIT。`;

/* ---------- 主題切換 ---------- */
const themeBtns = document.querySelectorAll("[data-theme-btn]");
function applyTheme(pref) {
  const dark = pref === "dark" ||
    (pref === "system" && matchMedia("(prefers-color-scheme: dark)").matches);
  document.documentElement.dataset.theme = dark ? "dark" : "light";
  document.documentElement.dataset.themePref = pref;
  themeBtns.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.themeBtn === pref)));
  try { localStorage.setItem("ohb-theme", pref); } catch (e) {}
}
themeBtns.forEach(b => b.addEventListener("click", () => applyTheme(b.dataset.themeBtn)));
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
  if (document.documentElement.dataset.themePref === "system") applyTheme("system");
});
applyTheme(document.documentElement.dataset.themePref || "system");

/* ---------- 視圖切換 ---------- */
const viewBtns = document.querySelectorAll("[data-view-btn]");
function applyView(view) {
  $("parts").classList.toggle("list", view === "list");
  viewBtns.forEach(b => b.setAttribute("aria-pressed", String(b.dataset.viewBtn === view)));
  try { localStorage.setItem("ohb-view", view); } catch (e) {}
}
viewBtns.forEach(b => b.addEventListener("click", () => applyView(b.dataset.viewBtn)));
try { applyView(localStorage.getItem("ohb-view") || "grid"); } catch (e) { applyView("grid"); }

/* ---------- 篩選狀態 ---------- */
const state = { q: "", group: "", range: "", verOnly: false, pricedOnly: false, customFilter: "", sort: "default" };
const RANGES = [
  ["", "全部價格"], ["0-10", "¥10 內"], ["10-50", "¥10–50"], ["50-100", "¥50–100"],
  ["100-500", "¥100–500"], ["500-", "¥500+"]
];
const groups = [...new Set(parts.map(p => p.group))]
  .sort((a,b) => parts.filter(p=>p.group===b).length - parts.filter(p=>p.group===a).length);
$("groupList").innerHTML =
  `<button type="button" class="fbtn" data-group="" aria-pressed="true">全部分組<span class="n">${parts.length}</span></button>` +
  groups.map(g => `<button type="button" class="fbtn" data-group="${esc(g)}" aria-pressed="false">` +
    `${esc(groupLabel(g))}<span class="n">${parts.filter(p=>p.group===g).length}</span></button>`).join("");
$("priceChips").innerHTML = RANGES.map(([v,t]) =>
  `<button type="button" class="chip" data-range="${v}" aria-pressed="${v===""}">${t}</button>`).join("");

function inRange(p) {
  if (!state.range) return true;
  if (p.priceLow == null) return false;
  const [lo, hi] = state.range.split("-");
  return p.priceLow >= Number(lo) && (hi === "" || p.priceLow < Number(hi));
}
function badge(p) {
  if (p.verified) return `<span class="tag ver">${esc(p.kindLabel)}</span>`;
  if (p.priceLow == null) return `<span class="tag warn">${esc(p.kindLabel)}</span>`;
  return `<span class="tag ref">${esc(p.kindLabel)}</span>`;
}
const AMZ_RATE = 7.15;
function amzLine(p){
  const a = p.amazon;
  if (!a) return `<div class="amz">Amazon 價待補</div>`;
  if (a.usdLow == null) return `<div class="amz" title="${esc(a.note||"")}">Amazon 價待核實</div>`;
  const usd = a.usdLow === a.usdHigh ? "$" + a.usdLow.toFixed(2) : "$" + a.usdLow.toFixed(2) + "–$" + a.usdHigh.toFixed(2);
  const cny = a.usdLow === a.usdHigh ? "¥" + Math.round(a.usdLow*AMZ_RATE) : "¥" + Math.round(a.usdLow*AMZ_RATE) + "–¥" + Math.round(a.usdHigh*AMZ_RATE);
  const inner = `Amazon <b>${usd}</b>（約 ${cny}，匯率 ${AMZ_RATE}）`;
  return `<div class="amz" title="${esc(a.note||"")} · 核價 ${esc(a.checkedAt||"")}">${a.url ? `<a href="${esc(a.url)}" target="_blank" rel="noopener nofollow">${inner} ↗</a>` : inner}</div>`;
}
function card(p, i) {
  return `<article class="card${i < 24 ? " card-in" : ""}" data-part-slug="${esc(p.slug)}"${i < 24 ? ` style="animation-delay:${i * 24}ms"` : ""} tabindex="0" aria-label="${esc(p.name)}">
    <div class="thumb">${p.image
      ? `<img src="${esc(p.image)}" alt="${esc(p.name)} 產品圖" loading="lazy">`
      : `<div class="noimg">暫無圖片</div>`}</div>
    <div class="cbody">
      <div class="name">${esc(p.name)}</div>
      <div class="spec" title="${esc(p.spec)}">${esc(p.spec)}</div>
      <div class="price ${p.priceLow==null?"none":""}">${priceText(p)}</div>
      ${amzLine(p)}
      <div class="tags">${badge(p)}<span class="tag cat">${esc(p.category)}</span>${p.checkedAt ? `<span class="tag date">檢索 ${esc(p.checkedAt)}</span>` : ""}</div>
      ${p.note ? `<div class="note" title="${esc(p.note)}">${esc(p.note)}</div>` : ""}
      <div class="src">${p.sourceUrl ? `<a href="${esc(p.sourceUrl)}" target="_blank" rel="noopener">價格來源 ↗</a>` : ""}</div>
      ${(DATA.models||{})[p.slug] ? `<button type="button" class="btn3d" data-model3d="${esc(p.slug)}" data-model3d-name="${esc(p.name)}" data-model3d-img="${esc(p.image||"")}">🧊 3D 查看</button>` : ""}
      ${["led-kit-5mm","sg90","hc-sr04","dht22","buzzer-module","ldr-sensor-module","pir-hc-sr501","relay-module","ws2812-strip","capacitor-kit","hall-sensor-module","soil-moisture","ld2410"].includes(p.slug) ? `<button type="button" class="plab-btn" data-plab="${esc(p.slug)}">🔬 小實驗</button>` : ""}
    </div>
  </article>`;
}
function renderParts() {
  const tokens = toSimp(state.q).toLowerCase().split(/\s+/).filter(Boolean);
  let list = parts.filter(p =>
    (!state.group || p.group === state.group) &&
    (!state.verOnly || p.verified) &&
    (!state.pricedOnly || p.priceLow != null) &&
    (!state.customFilter ||
      (state.customFilter === "multi" && (((p.offers||[]).filter(o=>o.priceLow!=null).length >= 2) || (p.priceLow != null && p.amazon && p.amazon.usdLow != null))) ||
      (state.customFilter === "amz" && !!(p.amazon && p.amazon.usdLow != null)) ||
      (state.customFilter === "unverified" && p.priceLow == null)) &&
    inRange(p) &&
    tokens.every(t => toSimp(p.name + " " + p.spec + " " + p.category + " " + p.group + " " + p.slug)
      .toLowerCase().includes(t)));
  const byPrice = (a,b) => (a.priceLow ?? 1e12) - (b.priceLow ?? 1e12);
  if (state.sort === "low") list.sort(byPrice);
  else if (state.sort === "high") list.sort((a,b) =>
    (b.priceHigh ?? -1) - (a.priceHigh ?? -1) || byPrice(a,b));
  else if (state.sort === "name") list.sort((a,b) => a.name.localeCompare(b.name, "zh"));
  else list.sort((a,b) => groupLabel(a.group).localeCompare(groupLabel(b.group), "zh") || byPrice(a,b));
  $("parts").innerHTML = list.map(card).join("");
  $("qClear").hidden = !$("q").value;
  $("empty").hidden = list.length > 0;
  const active = [state.q, state.group, state.range, state.verOnly, state.pricedOnly, state.customFilter].filter(Boolean).length;
  $("count").innerHTML = `顯示 <b>${list.length}</b> / ${parts.length} 項` +
    (active ? ` · 已啓用 ${active} 個篩選條件` : "");
}
let qTimer = null;
$("q").addEventListener("input", e => {
  $("qClear").hidden = !e.target.value;
  clearTimeout(qTimer);
  qTimer = setTimeout(() => { state.q = e.target.value.trim(); renderParts(); }, 140);
});
$("qClear").addEventListener("click", () => {
  $("q").value = ""; state.q = ""; renderParts(); $("q").focus();
});
$("emptyReset").addEventListener("click", () => $("clearFilters").click());
$("sort").addEventListener("change", e => { state.sort = e.target.value; renderParts(); });
$("groupList").addEventListener("click", e => {
  const btn = e.target.closest("[data-group]"); if (!btn) return;
  // 分組單選（與價格區間一致）：再點已選分組取消，回全部分組
  state.group = (btn.dataset.group && state.group === btn.dataset.group) ? "" : btn.dataset.group;
  document.querySelectorAll("#groupList .fbtn").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.group === state.group)));
  renderParts();
});
$("priceChips").addEventListener("click", e => {
  const btn = e.target.closest("[data-range]"); if (!btn) return;
  state.range = btn.dataset.range;
  document.querySelectorAll("#priceChips .chip").forEach(b =>
    b.setAttribute("aria-pressed", String(b === btn)));
  renderParts();
});
[["verOnly","verOnly"],["pricedOnly","pricedOnly"]].forEach(([id,key]) => {
  $(id).addEventListener("click", () => {
    state[key] = !state[key];
    $(id).setAttribute("aria-pressed", String(state[key]));
    renderParts();
  });
});
$("clearFilters").addEventListener("click", () => {
  Object.assign(state, { q:"", group:"", range:"", verOnly:false, pricedOnly:false, customFilter:"", sort:"default" });
  $("q").value = ""; $("sort").value = "default";
  document.querySelectorAll("#groupList .fbtn").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.group === "")));
  document.querySelectorAll("#priceChips .chip").forEach(b =>
    b.setAttribute("aria-pressed", String(b.dataset.range === "")));
  $("verOnly").setAttribute("aria-pressed", "false");
  $("pricedOnly").setAttribute("aria-pressed", "false");
  renderParts();
  if (window.ohbToast) window.ohbToast("已清除全部篩選");
});
$("filterToggle").addEventListener("click", () => {
  const open = $("filters").classList.toggle("open");
  $("filterToggle").setAttribute("aria-expanded", String(open));
});
window.OHB_BRIDGE = Object.assign(window.OHB_BRIDGE || {}, {
  toSimp: toSimp,
  applyTheme: applyTheme,
  getPartsState: () => Object.assign({}, state),
  setPartsFilter: (opts) => {
    if (!opts) return;
    if ("q" in opts) { state.q = opts.q || ""; $("q").value = state.q; }
    if ("group" in opts) {
      state.group = opts.group || "";
      document.querySelectorAll("#groupList .fbtn").forEach(b =>
        b.setAttribute("aria-pressed", String(b.dataset.group === state.group)));
    }
    if ("range" in opts) {
      state.range = opts.range || "";
      document.querySelectorAll("#priceChips .chip").forEach(b =>
        b.setAttribute("aria-pressed", String(b.dataset.range === state.range)));
    }
    if ("verOnly" in opts) { state.verOnly = !!opts.verOnly; $("verOnly").setAttribute("aria-pressed", String(state.verOnly)); }
    if ("pricedOnly" in opts) { state.pricedOnly = !!opts.pricedOnly; $("pricedOnly").setAttribute("aria-pressed", String(state.pricedOnly)); }
    if ("customFilter" in opts) state.customFilter = opts.customFilter || "";
    if ("sort" in opts) { state.sort = opts.sort || "default"; $("sort").value = state.sort; }
    renderParts();
  }
});
renderParts();


/* ---------- 創意庫 + 火花碰撞器 + 五段推導（與工作台同口徑） ---------- */
const STATUS_LABEL = {idea:"靈感",evaluating:"評估中",want:"想做",building:"在做",done:"已完成",dropped:"已放棄"};
const SIM_LABEL = {unverified:"仿真未驗證",project_created:"已建 iterx 項目",build_passed:"編譯通過",sim_passed:"仿真通過"};
const PROCURE_LABEL = {not_started:"未開始",pricing:"待淘寶核價",ordered:"已下單",arrived:"已到貨"};
/* 卡片總價/costScore 口徑與 BOM 預估單一致：整機價排除可選件（optional 或 kind=optional） */
function bomTotals(bom){let low=0,high=0,priced=0,unpriced=0,optional=0;for(const r of bom||[]){if(r.optional||r.kind==="optional"){optional++;continue;}if(r.priceLow==null||r.priceHigh==null)unpriced++;else{priced++;low+=r.priceLow*(r.qty||1);high+=r.priceHigh*(r.qty||1);}}return{low,high,priced,unpriced,optional};}
function costScore(bom){const{low,high,priced}=bomTotals(bom);if(!priced)return null;const mid=(low+high)/2;return mid<=100?5:mid<=300?4:mid<=800?3:mid<=2000?2:1;}
function ideaStages(idea){
  const simDone=idea.simStatus==="sim_passed", procureDone=idea.procureStatus==="arrived", finished=!!idea.finishedAt;
  return [
    {label:"創意",state:"done",detail:"已立項進創意庫"},
    {label:"仿真驗證",state:simDone?"done":"current",detail:SIM_LABEL[idea.simStatus]+(idea.simCheckedAt?" · "+idea.simCheckedAt:"")},
    {label:"採購",state:procureDone?"done":(idea.procureStatus!=="not_started"||simDone)?"current":"todo",detail:simDone?PROCURE_LABEL[idea.procureStatus]:"未仿真通過，不進採購"},
    {label:"組裝",state:finished?"done":procureDone?"current":"todo",detail:finished?"組裝完成":(idea.assemblySteps||[]).length?idea.assemblySteps.length+" 步指導已備":"步驟+圖片指導待備"},
    {label:"成品",state:finished?"done":"todo",detail:finished?"驗收 "+idea.finishedAt:"點亮驗收+記錄"}];
}
const stageBar = idea => `<div class="stagebar" role="img" aria-label="五段進度">${ideaStages(idea).map(st=>
  `<div class="${st.state}" title="${esc(st.label)}：${esc(st.detail)}"><i></i>${esc(st.label)}${st.state==="done"?" ✓":""}</div>`).join("")}</div>`;
const scoreBar = (label,v) => `<div class="scorebar"><span>${label}</span><span class="segs">${[1,2,3,4,5].map(i=>`<i class="${v!=null&&i<=v?"on":""}"></i>`).join("")}</span><b>${v??"?"}</b></div>`;

/* ---------- A 視覺卡：核心零件圖 / 價格徽章 / 五段細進度條（與網站版同口徑） ---------- */
const vcardPartByName = Object.fromEntries(parts.map(p => [p.name, p]));
const IDEA_CORE_SLUG = {4:"epaper-213",14:"max30102",16:"ld2410",17:"soil-moisture"};
const EXT_CORE_SLUG = {
  "ESP-SR 离线语音命令（乐鑫官方）":"su-03t","ESP-WHO 视觉框架（乐鑫官方）":"esp32-cam",
  "LD2410 在场感知节点（ESPHome）":"ld2410","Willow 本地语音助手":"esp32-s3-box-3",
  "Home Assistant Voice PE 固件":"voice-pe-hardware","ESP-BOX AIoT 开发平台（乐鑫官方）":"esp32-s3-box-3",
  "SenseCAP Watcher 固件（Seeed）":"sensecap-watcher","esp-tflite-micro（乐鑫官方 TinyML）":"xiao-esp32s3-sense",
  "RoboEyes 机器人眼睛库":"oled-096","LVGL 嵌入式 UI 库":"m5stack-cores3","ESPHome":"ld2410",
  "Tasmota":"relay-module","Watchy 开源墨水屏手表":"watchy-board",
  "OpenEPaperLink 电子价签系统":"epaper-price-tag","Meshtastic 离网 Mesh 通信":"lilygo-t-beam",
  "OpenMQTTGateway 多协议网关":"pn532-nfc-module","WLED 智能灯带固件":"ws2812-strip",
  "Hailo RPi5 Examples（Pi 5 + Hailo NPU）":"ai-hat-hailo8l",
  "Raspberry Pi AI Camera（IMX500）":"pi-ai-camera-imx500","Frigate NVR（本地 AI 监控）":"rtsp-ip-camera",
  "TitPi（AI 喂鸟器认种）":"bird-feeder-shell","FeatherFeed（三级喂鸟系统）":"arducam-imx519",
  "Linux Voice Assistant（HA 语音卫星）":"respeaker-2mic-hat",
  "MagicMirror²（智能魔镜/信息屏）":"touch-display-7inch","DonkeyCar（模仿学习自动驾驶小车）":"robot-chassis",
  "Raspberry Pi Weather Station（官方气象站）":"wind-rain-sensor-kit",
  "Pimoroni Weather HAT + Inky 气象牌":"weather-hat","RetroPie（复古游戏机）":"bluetooth-gamepad",
  "PiKVM（IP-KVM 远程控制）":"hdmi-capture"};
function vcardMedia(part, badge, badgeTitle){
  const img = part && part.image
    ? `<img src="${esc(part.image)}" alt="${esc(part.name)} 實拍圖（核心零件）" loading="lazy" width="640" height="480">`
    : `<div class="noimg"><span>核心零件</span><small>圖片待補</small></div>`;
  return `<div class="vcard-media">${img}<span class="vcard-price" title="${esc(badgeTitle)}">${esc(badge)}</span></div>`;
}
function vcardProgress(stages){
  const segs = stages.map(st=>`<i class="${st.state}" title="${esc(st.label)}：${esc(st.detail)}"></i>`).join("");
  const done = stages.filter(st=>st.state==="done").map(st=>st.label);
  const cur = stages.find(st=>st.state==="current");
  const now = cur
    ? (done.length ? `<span class="vcard-done">${done.map(d=>esc(d)+"✓").join(" ")}</span> · 當前：${esc(cur.label)}`
                   : `當前：${esc(cur.label)}`)
    : `<span class="vcard-done">五段已完成 ✓</span>`;
  return `<div class="vcard-progress"><div class="vcard-segs" role="img" aria-label="五段進度">${segs}</div>` +
    `<p class="vcard-stage"><span class="vcard-stage-now">${now}</span>` +
    `<span class="vcard-detail">詳情 →</span></p></div>`;
}
function budgetBadge(budget){
  const b = budget || "";
  const m = b.match(/¥\s*[\d,.]+(?:\s*[–—-]\s*¥?[\d,.]+)?/);
  if(!m) return /免費|免费/.test(b) ? "軟件免費" : "預算待核實";
  if(/^(軟件免費|软件免费)/.test(b)) return "軟件免費";
  const amt = m[0].replace(/\s/g,""), head = b.slice(0,m.index);
  if(/(超|明顯超)\s*$/.test(head)) return "超"+amt;
  const sufCh = (b.slice(m.index+m[0].length).trim()[0]||"");
  const suf = (sufCh==="起"||sufCh==="內"||sufCh==="内") ? (sufCh==="内"?"內":sufCh) : "";
  if(head.includes("已知件")) return "已知件 "+amt+suf;
  if(head.includes("遷移版")||head.includes("迁移版")) return "遷移版 "+amt+suf;
  if(head.includes("下位機")||head.includes("下位机")) return "下位機"+amt+suf;
  if(head.includes("主控")) return "主控"+amt+suf;
  if(head.includes("平替")) return "平替 "+amt+suf;
  if(head.includes("參考")||head.includes("参考")) return "參考"+amt+suf;
  return amt+suf;
}
$("ideas").innerHTML = ideas.map(idea=>{
  const t=bomTotals(idea.bom), cost=costScore(idea.bom);
  const dims=[idea.feasibility,idea.fun,idea.usefulness,...(cost!=null?[cost]:[])];
  const composite=(dims.reduce((a,b)=>a+b,0)/dims.length).toFixed(1);
  const core = partBySlug[IDEA_CORE_SLUG[idea.id]] ||
    (idea.bom||[]).map(r=>vcardPartByName[r.name]).find(Boolean) || null;
  const badge = t.priced ? money(t.low)+(t.high!==t.low?"–"+money(t.high):"") : "價格待核實";
  const badgeTitle = "整機 BOM 預估（核心件+輔料已計價項）" +
    (t.unpriced ? `，另 ${t.unpriced} 項待核實未計入` : "，BOM 已全部計價") +
    `；場景 ${idea.scene}；${SIM_LABEL[idea.simStatus]}；${STATUS_LABEL[idea.status]||idea.status}；難度 ${idea.difficulty}/5`;
  return `<article class="proj idea vcard" id="idea-${idea.id}" data-open-idea="${idea.id}" tabindex="0" role="button" aria-haspopup="dialog" aria-label="查看項目詳情：${esc(idea.title)}" title="${esc(idea.title)}">
    ${vcardMedia(core, badge, badgeTitle)}
    <div class="vcard-body">
      <h3 class="vcard-title">${esc(idea.title)}</h3>
      <p class="vcard-meta"><span class="vcard-tag">${esc(idea.platform)}</span><span class="vcard-tag">${esc(idea.aiCapability)}</span><span class="vcard-score" role="img" aria-label="綜合分 ${composite} / 5">★ ${composite}</span></p>
      <p class="vcard-desc" title="${esc(idea.pitch)}">${esc(idea.pitch)}</p>
      ${vcardProgress(ideaStages(idea))}
      <p class="vcard-next"><span data-next-text></span></p>
    </div>
  </article>`;}).join("");

/* 火花碰撞器 */
const fillSelect=(id,vals,def)=>{$(id).innerHTML=vals.map(v=>`<option ${v===def?"selected":""}>${esc(v)}</option>`).join("");};
fillSelect("slotPlatform",sparkVocab.platforms||[],"ESP32");
fillSelect("slotAi",sparkVocab.aiCapabilities||[],"大模型對話");
fillSelect("slotScene",sparkVocab.scenes||[],"桌面");
function sparkRender(){
  const p=$("slotPlatform").value,a=$("slotAi").value,sc=$("slotScene").value;
  const hits=ideas.filter(i=>i.platform===p&&i.aiCapability===a&&i.scene===sc);
  const near=ideas.filter(i=>[i.platform===p,i.aiCapability===a,i.scene===sc].filter(Boolean).length===2);
  $("sparkOut").innerHTML = `<b>${esc(p)} × ${esc(a)} × ${esc(sc)}</b>` + (hits.length
    ? `<div>創意庫已有 ${hits.length} 個同組合點子：${hits.map(i=>`<a href="#idea-${i.id}">${esc(i.title)}</a>`).join("、")}</div>`
    : `<div>新組合，草稿骨架：用 ${esc(p)} 做${esc(sc)}場景的「${esc(a)}」設備——先從價格冊挑主控與關鍵模塊組 BOM 算賬，再進 iterx 仿真驗證，未仿真通過不進採購。</div>`)
    + (near.length?`<div class="meta">相鄰組合參考：${near.slice(0,4).map(i=>`<a href="#idea-${i.id}">${esc(i.title)}</a>`).join("、")}</div>`:"");
}
$("sparkGo").addEventListener("click",sparkRender);
$("sparkRoll").addEventListener("click",()=>{
  const pick=arr=>arr[Math.floor(Math.random()*arr.length)];
  $("slotPlatform").value=pick(sparkVocab.platforms);$("slotAi").value=pick(sparkVocab.aiCapabilities);$("slotScene").value=pick(sparkVocab.scenes);
  sparkRender();
});
sparkRender();

/* ---------- 整機 BOM ---------- */
$("examples").innerHTML = examples.map((e, idx) => `
  <article class="proj" data-open-example="${idx}" tabindex="0" role="button" aria-haspopup="dialog" aria-label="查看項目詳情：${esc(e.title)}" title="點擊查看五段詳情">
    <div class="proj-head"><div class="name">${esc(e.title)}</div>
      <div class="total">${e.totalLow == null ? "價格待核實" :
        money(e.totalLow) + (e.totalHigh !== e.totalLow ? "–" + money(e.totalHigh) : "")}</div></div>
    ${(()=>{const st=sim.statuses.find(x=>e.title.includes(x.match));return st?`<div style="margin:8px 0"><span class="sim-badge ${(st.status==="仿真通过"||st.status==="仿真通過")?"pass":(st.status==="未验证"||st.status==="未驗證")?"":"mid"}">仿真驗證：${esc(st.status)}${st.date?" · "+esc(st.date):""}</span><div class="stages">${(st.stageStates||[]).map((v,i)=>`<span class="${v}">${v==="done"?"✓ ":""}${esc(sim.flow[i]?.step||"")}</span>`).join("")}</div></div>`:"";})()}
    <div class="note" style="-webkit-line-clamp:3">${esc(e.pitch)}</div>
    <ul class="bom">${e.bom.map(r =>
      `<li><span>${esc(r.name)} ×${r.qty}</span><b>${r.priceLow == null ? "待核實" :
        money(r.priceLow) + (r.priceHigh !== r.priceLow ? "–" + money(r.priceHigh) : "")}</b></li>`).join("")}
    </ul>
    <div class="meta">${esc(e.platform)} · ${esc(e.aiCapability)} · ${esc(e.scene || "")}` +
    `${e.unpricedCount ? ` · 另 ${e.unpricedCount} 項待核實未計入` : " · BOM 已全部計價"}</div>
  </article>`).join("");

/* ---------- 買前驗證 ---------- */
$("sim-principle").textContent = sim.principle || "";
$("sim-flow").innerHTML = sim.flow.map((f,i)=>`
  <article class="step"><b>${i+1}. ${esc(f.step)}</b>
    <div class="who">${esc(f.who)}</div><div class="meta">${esc(f.detail)}</div></article>`).join("");
const stageNames = sim.flow.map(f=>f.step);
const stagesHtml = x => `<div class="stages">${(x.stageStates||[]).map((st,i)=>
  `<span class="${st}" title="${esc((x.stageNotes||[])[i]||"")}">${st==="done"?"✓ ":""}${esc(stageNames[i]||"")}</span>`).join("")}</div>`;
$("sim-status").innerHTML = ideas.map(idea=>{
  const rec=simRecords.find(r=>r.ideaId===idea.id);
  const result = idea.simNote || (idea.simStatus==="unverified" ? "待建 iterx 項目驗證。" : SIM_LABEL[idea.simStatus]);
  return `<tr><td><a href="#idea-${idea.id}">${esc(idea.title)}</a></td>
  <td>${stageBar(idea)}</td>
  <td><span class="sim-badge ${idea.simStatus==="sim_passed"?"pass":idea.simStatus==="unverified"?"":"mid"}">${esc(SIM_LABEL[idea.simStatus])}${idea.simCheckedAt?" · "+esc(idea.simCheckedAt):""}</span></td>
  <td>${esc(result)} <a href="#idea-${idea.id}">查看五段詳情 →</a></td></tr>`;}).join("");
$("asm-note").textContent = (sim.assemblyTemplate||{}).note || "";
$("asm-steps").innerHTML = ((sim.assemblyTemplate||{}).steps||[]).map((f,i)=>`
  <article class="step"><b>${i+1}. ${esc(f.title)}</b>
    <div class="who">🖼 ${esc(f.image)}</div><div class="meta">${esc(f.detail)}</div>
    ${f.soldering?`<div class="meta" style="margin-top:6px">🔥 焊接注意：${esc(f.soldering)}</div>`:""}</article>`).join("");

/* ---------- 外部項目 ---------- */
function licClass(lic) {
  const s = String(lic || "");
  if (/noncommercial|非商用|CC BY-NC/i.test(s)) return "noncom";
  if (/GPL|AGPL|EUPL/i.test(s)) return "copyleft";
  if (/MIT|Apache|BSD/i.test(s)) return "";
  return "unknown";
}
const cats = [...new Set(external.map(x => x.category))];
$("external").innerHTML = cats.map(c => `
  <h3 class="cat">${esc(c)} · ${external.filter(x=>x.category===c).length} 個</h3>
  <div class="vcard-grid">${external.filter(x => x.category === c).map(x => {
    const core = partBySlug[EXT_CORE_SLUG[x.name]] ||
      x.parts.map(s=>partBySlug[s]).find(Boolean) || null;
    const stages = [
      {label:"創意",state:"done",detail:"已收錄進外部項目索引"},
      {label:"仿真驗證",state:"current",detail:"仿真未驗證，照原項目方案跑 iterx"},
      {label:"採購",state:"todo",detail:"未仿真通過，不進採購"},
      {label:"組裝",state:"todo",detail:"組裝指導見原項目文檔"},
      {label:"成品",state:"todo",detail:"點亮驗收+記錄"}];
    return `
    <article class="ext vcard" data-open-external="${external.indexOf(x)}" tabindex="0" role="button" aria-haspopup="dialog" aria-label="查看項目詳情：${esc(x.name)}" title="${esc(x.name)} · 點擊查看 BOM 拆解與 3D 拆解">
      ${vcardMedia(core, budgetBadge(x.budget), "原項目預算口徑：" + x.budget)}
      <div class="vcard-body">
        <h3 class="vcard-title">${esc(x.name)}</h3>
        <p class="vcard-meta"><span class="vcard-tag">${esc(x.category)}</span><span class="vcard-tag ${licClass(x.license)}" title="許可證：${esc(x.license)}">${esc(x.license)}</span><span class="vcard-score" role="img" aria-label="難度 ${x.difficulty} / 5" title="難度 ${x.difficulty} / 5"><span class="vcard-stars">${"★".repeat(x.difficulty)}${"☆".repeat(5-x.difficulty)}</span></span></p>
        <p class="vcard-desc" title="${esc(x.note)}">${esc(x.note)}</p>
        ${vcardProgress(stages)}
        <p class="vcard-next" title="所用零件：${esc(x.parts.map(s => partBySlug[s]?.name ?? s).join("、"))}"><b>下一步：</b>進詳情看 BOM 拆解 + 3D 拆解</p>
      </div>
    </article>`;}).join("")}
  </div>`).join("");

window.OHB_DRAWER = {ideas: ideas, simRecords: simRecords, parts: parts, examples: examples, external: external,
  simStatuses: sim.statuses || [], decomposeRules: DATA.decomposeRules || {}, models: DATA.models || {}, asset: "repo"};
/* ---------- 五段工作流：流程條 / 段位篩選 / 項目詳情抽屜（兩處模板共用） ---------- */
(function () {
  var CFG = window.OHB_DRAWER || {};
  var ideas = CFG.ideas || [], simRecords = CFG.simRecords || [], parts = CFG.parts || [],
      examples = CFG.examples || [], simStatuses = CFG.simStatuses || [];
  var $ = function (id) { return document.getElementById(id); };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
    return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]; }); };
  var money = function (v) { return "¥" + (Number.isInteger(v) ? v.toLocaleString() : (+v).toFixed(2)); };
  var range = function (lo, hi) { return lo == null ? "價格待核實" :
    money(lo) + (hi != null && hi !== lo ? "–" + money(hi) : ""); };
  var STATUS_LABEL = {idea:"靈感",evaluating:"評估中",want:"想做",building:"在做",done:"已完成",dropped:"已放棄"};
  var SIM_LABEL = {unverified:"仿真未驗證",project_created:"已建 iterx 項目",build_passed:"編譯通過",sim_passed:"仿真通過"};
  var PROCURE_LABEL = {not_started:"未開始",pricing:"待淘寶核價",ordered:"已下單",arrived:"已到貨"};
  var STAGE_NAMES = ["創意","仿真驗證","採購","組裝","成品"];
  var STAGE_KEYS = ["idea","sim","procure","assembly","finished"];
  var STAGE_OUTPUT = ["點子卡 + 方案與 BOM 草案","iterx check/build/sim 產物與接線圖",
    "BOM 清單與合計（價格冊核價）","組裝步驟 + 配圖 + 焊接注意","點亮驗收記錄"];

  /* BOM 預估單分組口徑（三處拆解共用）：核心件/輔料/可選件。
     optional=true 或 kind=optional → 可選件（另計，不進整機價）；
     kind=aux，或名稱含輔料詞，或 role/note 含「輔料/接線」→ 輔料；其餘核心件。
     存量 BOM 無 kind/optional 時按名稱推斷輔料、無可選件則不顯示空組。 */
  var BOM_AUX_WORDS = ["面包板", "麵包板", "麵包板", "杜邦线", "杜邦線", "螺丝", "螺絲", "扎带", "紮帶", "热缩管", "熱縮管", "焊锡", "焊錫", "胶带", "膠帶", "排针", "排針", "跳线", "跳線"];
  var BOM_GROUPS = [["core", "核心件"], ["aux", "輔料"], ["optional", "可選件"]];
  function bomKind(r) {
    if (!r) return "core";
    if (r.optional || r.kind === "optional") return "optional";
    if (r.kind === "aux" || r.kind === "core") return r.kind;
    var name = String(r.name || "");
    for (var i = 0; i < BOM_AUX_WORDS.length; i++)
      if (name.indexOf(BOM_AUX_WORDS[i]) !== -1) return "aux";
    var roleNote = String(r.role || "") + " " + String(r.note || "");
    if (/輔料|辅料|接線|接线/.test(roleNote)) return "aux";
    return "core";
  }
  /* 整機價 = 核心件 + 輔料的已計價項；可選件另計（optLow/optHigh），待核實項不計入、不編價。
     卡片總價 / costScore / 抽屜合計 / 預估單共用此口徑。 */
  function bomTotals(bom) {
    var groups = {};
    BOM_GROUPS.forEach(function (pair) {
      groups[pair[0]] = {low: 0, high: 0, priced: 0, unpriced: 0, count: 0};
    });
    (bom || []).forEach(function (r) {
      var g = groups[bomKind(r)], q = r.qty || 1;
      g.count++;
      if (r.priceLow == null || r.priceHigh == null) g.unpriced++;
      else { g.priced++; g.low += r.priceLow * q; g.high += r.priceHigh * q; }
    });
    var core = groups.core, aux = groups.aux, opt = groups.optional;
    return {low: core.low + aux.low, high: core.high + aux.high,
            priced: core.priced + aux.priced, unpriced: core.unpriced + aux.unpriced,
            optional: opt.count, optLow: opt.low, optHigh: opt.high,
            optPriced: opt.priced, optUnpriced: opt.unpriced, groups: groups};
  }
  function costScore(bom) {
    var t = bomTotals(bom); if (!t.priced) return null;
    var mid = (t.low + t.high) / 2;
    return mid <= 100 ? 5 : mid <= 300 ? 4 : mid <= 800 ? 3 : mid <= 2000 ? 2 : 1;
  }
  function composite(idea) {
    var cost = costScore(idea.bom);
    var dims = [idea.feasibility, idea.fun, idea.usefulness].concat(cost != null ? [cost] : []);
    return (dims.reduce(function (a, b) { return a + b; }, 0) / dims.length).toFixed(1);
  }
  /* 段位桶：卡在哪一步（創意段=還沒進仿真，仿真中=已建項目/編譯未過，待採購=仿真已過待下單） */
  function bucketOf(idea) {
    if (idea.finishedAt) return "finished";
    if (idea.procureStatus === "arrived") return "assembly";
    if (idea.simStatus === "sim_passed") return "procure";
    if (idea.simStatus === "project_created" || idea.simStatus === "build_passed") return "sim";
    return "idea";
  }
  var BUCKETS = [["all","全部"],["idea","創意段"],["sim","仿真中"],["procure","待採購"],
                 ["assembly","組裝中"],["finished","已成品"]];
  function nextAction(idea) {
    switch (bucketOf(idea)) {
      case "finished": return "已驗收" + (idea.finishedAt ? " · " + idea.finishedAt : "");
      case "assembly": return "按組裝步驟裝配並點亮驗收";
      case "procure": return idea.procureStatus === "ordered" ? "等到貨後進入組裝"
        : idea.procureStatus === "pricing" ? "核完價按 BOM 下單" : "按 BOM 清單下單採購";
      case "sim": return "跑通 iterx check/build/sim";
      default: return "建 iterx 項目跑仿真驗證";
    }
  }
  /* 五段狀態：done / current（當前關卡）/ locked（未到，帶解鎖條件） */
  function stageStates(idea) {
    var simDone = idea.simStatus === "sim_passed";
    var arrived = idea.procureStatus === "arrived";
    var finished = !!idea.finishedAt;
    var steps = (idea.assemblySteps || []).length;
    return [
      {state: "done", chip: "✓ 已立項", detail: STATUS_LABEL[idea.status] || idea.status},
      {state: simDone ? "done" : "current",
       chip: simDone ? "✓ 已完成" + (idea.simCheckedAt ? " · " + idea.simCheckedAt : "")
                     : "當前關卡 · " + SIM_LABEL[idea.simStatus],
       detail: SIM_LABEL[idea.simStatus] + (idea.simCheckedAt ? " · " + idea.simCheckedAt : ""),
       next: simDone ? "" : "在工作台建 iterx 項目，跑通 check（接線校驗）/ build（編譯）/ sim（仿真）；公開頁不跑仿真。"},
      {state: arrived ? "done" : simDone ? "current" : "locked",
       chip: arrived ? "✓ 已到貨" : simDone ? "當前關卡 · " + PROCURE_LABEL[idea.procureStatus]
                                            : "🔒 待解鎖 · 未仿真通過不進採購",
       detail: simDone ? PROCURE_LABEL[idea.procureStatus] : "未仿真通過，不進採購",
       next: arrived ? "" : simDone ? "對照下方 BOM 核價下單；待核實項先核價再下單，不編價。"
                                    : "解鎖條件：仿真段通過。下方 BOM 先作預算草案算賬，不下單。"},
      {state: finished ? "done" : arrived ? "current" : "locked",
       chip: finished ? "✓ 組裝完成" : arrived ? "當前關卡 · 組裝中"
                     : "🔒 待解鎖" + (steps ? " · " + steps + " 步指導已備草案" : " · 指導待備"),
       detail: finished ? "組裝完成" : steps ? steps + " 步指導已備" : "步驟+圖片指導待備",
       next: finished ? "" : arrived ? "按下方步驟裝配，配圖逐步對照，焊接注意逐項核對。"
                                     : "解鎖條件：採購到貨。" + (steps ? "步驟草案可先預讀，實物到手再修訂。" : "到貨後按實物補步驟與配圖。")},
      {state: finished ? "done" : "locked",
       chip: finished ? "✓ 已驗收" + (idea.finishedAt ? " · " + idea.finishedAt : "") : "🔒 待解鎖 · 未成品",
       detail: finished ? "驗收 " + idea.finishedAt : "點亮驗收+記錄",
       next: finished ? "" : "解鎖條件：組裝完成並點亮驗收，記錄音質/功耗/穩定性等實物指標。"}
    ];
  }

  /* ---------- BOM 零件匹配價格冊（同名 → 近似） ---------- */
  var partByName = {};
  parts.forEach(function (p) { partByName[p.name] = p; });
  var norm = function (s) { return toSimp(String(s || "")).toLowerCase().replace(/[^a-z0-9\u4e00-\u9fff]/g, ""); };
  var tokens = function (s) { return String(s || "").toLowerCase().match(/[a-z]+\d+[a-z0-9]*/g) || []; };
  var matchCache = {};
  function editDist(a, b) {
    var prev = [], cur = [], i, j;
    for (j = 0; j <= b.length; j++) prev[j] = j;
    for (i = 1; i <= a.length; i++) {
      cur[0] = i;
      for (j = 1; j <= b.length; j++)
        cur[j] = Math.min(prev[j] + 1, cur[j - 1] + 1,
                          prev[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
      var tmp = prev; prev = cur; cur = tmp;
    }
    return prev[b.length];
  }
  /* 價格冊匹配：norm 全等 > norm 包含（短中文名如「門磁/繼電器」靠包含命中，
     同含時取 norm 更短者）> 編輯距離近者 > 型號 token 全等 > 複合名分片包含。
     包含權重遠高於 token 前綴，避免 ESP32-S3開發板 被 esp32s3 token 搶去配 XIAO；
     無包含/token/近距證據（如「不存在的量子傳感器XYZ」）保持未匹配，不硬湊。 */
  function matchPart(name) {
    if (name in matchCache) return matchCache[name];
    var found = partByName[name] || null;
    var rn = norm(name);
    if (!found && rn) {
      for (var i = 0; i < parts.length; i++)
        if (norm(parts[i].name) === rn) { found = parts[i]; break; }
    }
    if (!found && rn) {
      var rt = tokens(name);
      var chunks = String(name).split(/[/+＋、，,]/).map(norm).filter(Boolean);
      var best = null, bestScore = 0;
      parts.forEach(function (p) {
        var pn = norm(p.name), score = 0;
        if (rn.length >= 2 && (pn.indexOf(rn) !== -1 || rn.indexOf(pn) !== -1))
          score += 500 + Math.min(rn.length, pn.length) * 20 - Math.abs(rn.length - pn.length) * 5;
        else if (rn.length >= 4 && pn.length >= 4) {
          var d = editDist(rn, pn);
          if (d <= 2 && 1 - d / Math.max(rn.length, pn.length) >= 0.75) score += 420 - d * 60;
        }
        tokens(p.name).forEach(function (pt) {
          rt.forEach(function (t) {
            if (pt === t) score += 140 + pt.length * 10;
            else if (pt.length >= 4 && t.length >= 4 &&
                     (pt.indexOf(t) === 0 || t.indexOf(pt) === 0)) score += 35;
          });
        });
        chunks.forEach(function (cn) {
          if (cn === rn || cn.length < 2) return;
          if (pn.indexOf(cn) !== -1)
            score += 60 + cn.length * 15 - Math.max(0, pn.length - cn.length) * 2;
        });
        if (score > bestScore) { bestScore = score; best = p; }
      });
      if (bestScore >= 70) found = best;
    }
    matchCache[name] = found;
    return found;
  }
  function partImg(p) {
    if (!p || !p.image) return "";
    return CFG.asset === "site" ? "assets/hardware/" + String(p.image).split("/").pop() : p.image;
  }
  function simImg(path) {
    if (!path) return "";
    return CFG.asset === "site" ? "assets/hardware/" + String(path).split("/").pop() : path;
  }

  /* BOM 預估單：核心件/輔料/可選件三組分列，組小計 + 整機預估總價（核心+輔料已計價項），
     可選件另計小計，待核實項標註未計入不編價，價格冊未匹配明示、近似匹配保留標註。
     詳情抽屜與拆解結果共用；無可選件/輔料時不顯示空組。 */
  function bomTable(bom) {
    var t = bomTotals(bom);
    function rowHtml(r) {
      var p = matchPart(r.name), q = r.qty || 1;
      var nameHtml = p
        ? '<button type="button" class="part-link" data-part-search="' + esc(p.name) +
          '" title="在價格冊中查看：' + esc(p.name) + '">' + esc(r.name) + "</button>"
        : esc(r.name);
      var srcUrl = r.sourceUrl || (p && p.sourceUrl) || "";
      var srcNote = [r.sourceLabel, r.checkedAt].filter(Boolean).join(" · ");
      var unpriced = r.priceLow == null || r.priceHigh == null;
      return '<tr class="bom-row"><td>' + nameHtml + (p && p.name !== r.name
          ? '<span class="src-note">價格冊近似：' + esc(p.name) + "</span>" : "") +
        (!p ? '<span class="src-note">價格冊未匹配' +
              (unpriced ? "，價格待核實" : "（清單自帶價，未經價格冊核對）") + "</span>" : "") +
        (srcNote ? '<span class="src-note">' + esc(srcNote) + "</span>" : "") +
        (r.note ? '<span class="src-note">' + esc(r.note) + "</span>" : "") + "</td>" +
        '<td class="num">×' + q + "</td>" +
        '<td class="num">' + range(r.priceLow, r.priceHigh) + "</td>" +
        '<td class="num">' + (unpriced ? "待核實" : range(r.priceLow * q, r.priceHigh * q)) + "</td>" +
        "<td>" + (srcUrl ? '<a href="' + esc(srcUrl) + '" target="_blank" rel="noopener">來源 ↗</a>' : "—") + "</td></tr>";
    }
    var body = "";
    BOM_GROUPS.forEach(function (pair) {
      var key = pair[0], label = pair[1];
      var items = (bom || []).filter(function (r) { return bomKind(r) === key; });
      if (!items.length) return;
      var g = t.groups[key];
      body += '<tr class="bom-group"><td colspan="5">' + label +
        (key === "optional" ? "（另計，不進整機預估）" : "") + " · " + items.length + " 項</td></tr>" +
        items.map(rowHtml).join("") +
        '<tr class="bom-subtotal"><td>' + label + "小計（已計價 " + g.priced + " 項" +
        (g.unpriced ? "，另 " + g.unpriced + " 項待核實未計入" : "") + '）</td><td></td><td></td>' +
        '<td class="num">' + (g.priced ? range(g.low, g.high) : "待核實") + "</td><td></td></tr>";
    });
    if (!body) body = '<tr class="bom-row"><td colspan="5">暫無零件清單。</td></tr>';
    return '<div class="bom-wrap"><table class="bom-table"><thead><tr><th>零件</th><th class="num">數量</th>' +
      '<th class="num">單價區間</th><th class="num">小計</th><th>來源</th></tr></thead><tbody>' + body +
      "</tbody><tfoot><tr><td>整機預估總價（核心件+輔料已計價 " + t.priced + " 項" +
      (t.unpriced ? "，另 " + t.unpriced + " 項待核實未計入" : "，已全部計價") +
      '）</td><td></td><td></td>' +
      '<td class="num">' + (t.priced ? range(t.low, t.high) : "待核實") + "</td><td></td></tr>" +
      (t.optional ? '<tr class="bom-opt-total"><td>可選件另計小計（已計價 ' + t.optPriced + " 項" +
        (t.optUnpriced ? "，另 " + t.optUnpriced + " 項待核實未計入" : "") +
        '，不進整機預估）</td><td></td><td></td>' +
        '<td class="num">' + (t.optPriced ? range(t.optLow, t.optHigh) : "待核實") + "</td><td></td></tr>" : "") +
      "</tfoot></table></div>" +
      '<p class="muted">零件名可點：跳到價格冊並預填搜索。合計口徑：整機預估 = 核心件 + 輔料已計價項，' +
      "可選件另計不進整機價，待核實項未計入、不編價。</p>";
  }
  /* 純文本 BOM 清單（複製用）：標題/三組逐項/總價/待核實/價格來源日期/仿真閘門提醒 */
  function bomCopyText(title, bom, input) {
    var t = bomTotals(bom), dates = {};
    var lines = [(title || "硬件點子") + " BOM 預估單"];
    if (input) lines.push("需求：" + input);
    BOM_GROUPS.forEach(function (pair) {
      var key = pair[0], label = pair[1];
      var items = (bom || []).filter(function (r) { return bomKind(r) === key; });
      if (!items.length) return;
      lines.push("", "【" + label + (key === "optional" ? "（另計，不進整機預估）" : "") + "】");
      items.forEach(function (r) {
        var p = matchPart(r.name), q = r.qty || 1;
        var d = r.checkedAt || (p && p.checkedAt) || "";
        if (d) dates[d] = true;
        var unpriced = r.priceLow == null || r.priceHigh == null;
        var price = unpriced ? "單價待核實｜小計待核實"
          : "單價 " + range(r.priceLow, r.priceHigh) + "｜小計 " + range(r.priceLow * q, r.priceHigh * q);
        var tag = p ? (p.name !== r.name ? "｜價格冊近似：" + p.name : "")
          : "｜價格冊未匹配" + (unpriced ? "，價格待核實" : "（清單自帶價，未經價格冊核對）");
        lines.push("- " + r.name + " ×" + q + "｜" + price + tag + (r.note ? "｜" + r.note : ""));
      });
      var g = t.groups[key];
      lines.push(label + "小計：" + (g.priced ? range(g.low, g.high) : "待核實") +
        (g.unpriced ? "（另 " + g.unpriced + " 項待核實未計入）" : ""));
    });
    lines.push("", "整機預估總價（核心件+輔料，已計價 " + t.priced + " 項）：" +
      (t.priced ? range(t.low, t.high) : "待核實"));
    if (t.optional) lines.push("可選件小計（另計，不進整機預估）：" +
      (t.optPriced ? range(t.optLow, t.optHigh) : "待核實"));
    lines.push("待核實：" + (t.unpriced
        ? t.unpriced + " 項未計入整機預估，不編價" : "無（核心件+輔料已全部計價）") +
      (t.optUnpriced ? "；可選件另有 " + t.optUnpriced + " 項待核實未計入可選小計" : ""));
    var ds = Object.keys(dates).sort();
    lines.push("價格來源：本地價格冊匹配（近似項已標註，未匹配項不編價）" +
      (ds.length ? "；價格檢索日期：" + ds.join("、") : "；價格檢索日期：未標註"));
    lines.push("仿真閘門提醒：先跑 iterx check/build/sim 仿真驗證，通過後再採購下單；待核實項先核價。");
    return lines.join("\n");
  }
  function copyBomText(text, btn, status) {
    var done = function (ok) {
      if (status) status.textContent = ok ? "已複製 BOM 清單到剪貼板。"
        : "複製失敗：請選中下方清單文字手動複製。";
      if (window.ohbToast) window.ohbToast(ok ? "已複製 BOM 清單 ✓" : "複製失敗，請手動複製");
      if (btn) {
        var old = btn.dataset.label || btn.textContent;
        btn.dataset.label = old;
        btn.textContent = ok ? "已複製 ✓" : "複製失敗，請手動複製";
        setTimeout(function () { btn.textContent = old; }, 2200);
      }
    };
    var fallback = function () {
      try {
        var ta = document.createElement("textarea");
        ta.value = text; ta.setAttribute("readonly", "");
        ta.style.position = "fixed"; ta.style.opacity = "0";
        document.body.appendChild(ta); ta.select();
        var ok = document.execCommand && document.execCommand("copy");
        ta.remove(); done(!!ok);
      } catch (e) { done(false); }
    };
    if (navigator.clipboard && navigator.clipboard.writeText)
      navigator.clipboard.writeText(text).then(function () { done(true); }, fallback);
    else fallback();
  }

  /* ---------- 抽屜骨架 ---------- */
  var overlay = document.createElement("div");
  overlay.className = "drawer-overlay";
  var drawer = document.createElement("div");
  drawer.className = "drawer";
  drawer.setAttribute("role", "dialog");
  drawer.setAttribute("aria-modal", "true");
  drawer.setAttribute("aria-labelledby", "drawerTitle");
  drawer.hidden = true;
  drawer.innerHTML =
    '<div class="drawer-head"><div class="drawer-head-row">' +
    '<h2 class="drawer-title" id="drawerTitle"></h2>' +
    '<button type="button" class="drawer-close" aria-label="關閉詳情">✕</button></div>' +
    '<p class="drawer-pitch"></p><div class="drawer-chips"></div></div>' +
    '<nav class="drawer-nav" aria-label="五段工作流"></nav>' +
    '<div class="drawer-body"></div>';
  var lightbox = document.createElement("div");
  lightbox.className = "lightbox";
  lightbox.setAttribute("role", "dialog");
  lightbox.setAttribute("aria-modal", "true");
  lightbox.setAttribute("aria-label", "圖片放大查看");
  lightbox.innerHTML = '<button type="button" class="lightbox-close" aria-label="關閉放大圖">✕</button><img alt="">';
  document.body.appendChild(overlay);
  document.body.appendChild(drawer);
  document.body.appendChild(lightbox);
  var dTitle = drawer.querySelector(".drawer-title"), dPitch = drawer.querySelector(".drawer-pitch"),
      dChips = drawer.querySelector(".drawer-chips"), dNav = drawer.querySelector(".drawer-nav"),
      dBody = drawer.querySelector(".drawer-body"), dClose = drawer.querySelector(".drawer-close");
  var isOpen = false, opener = null, prevHash = "", savedScrollY = 0, currentIdeaId = null;
  function setHash(h) { /* file:// 下 replaceState 可能拋 SecurityError，降級為 hash 賦值 */
    try { history.replaceState(null, "", location.pathname + location.search + h); }
    catch (e) { if (location.hash !== h) location.hash = h; }
  }

  var scoreBar = function (label, v) {
    var segs = "";
    for (var i = 1; i <= 5; i++) segs += '<i class="' + (v != null && i <= v ? "on" : "") + '"></i>';
    return '<div class="scorebar"><span>' + label + '</span><span class="segs">' + segs +
      "</span><b>" + (v == null ? "?" : v) + "</b></div>";
  };
  function sectionHtml(idx, st, content) {
    return '<section class="dsec ' + st.state + '" id="dsec-' + STAGE_KEYS[idx] + '">' +
      '<div class="dsec-head"><span class="dsec-num">' + (st.state === "done" ? "✓" : idx + 1) + "</span>" +
      "<h3>" + STAGE_NAMES[idx] + '</h3><span class="state-chip ' + st.state + '">' + esc(st.chip) + "</span></div>" +
      '<p class="dsec-out">產物：' + STAGE_OUTPUT[idx] + "</p>" + content +
      (st.next ? '<p class="dsec-next"><b>下一步：</b>' + esc(st.next) + "</p>" : "") + "</section>";
  }

  /* ---------- 3D/熱點板卡查看器（自寫 CSS 3D，靈感來自瀏覽器內硬件説明書式交互） ---------- */
  var BOARD_VIEWERS = {
    22: {
      title: "桌面 AI 助手整機查看器",
      components: [
        {id:"mcu",no:1,side:"front",name:"ESP32-S3 開發板",sub:"N16R8 主控",x:8,y:16,w:34,h:62,
         desc:"整機主控：跑固件、連雲端語音對話 API、驅動 I2S 全雙工與 OLED。16MB Flash + 8MB PSRAM（小智類項目必需）。",
         pins:"GPIO5 BCLK · GPIO6 WS（與麥克風/功放共用時鐘）\nGPIO7 麥克風 SD · GPIO10 功放 DIN\nGPIO8 OLED SDA · GPIO9 OLED SCL · GPIO4 DHT22 DATA",
         part:"ESP32-S3 开发板",bomKey:"ESP32-S3",steps:[1,2]},
        {id:"oled",no:2,side:"front",name:"0.96寸 OLED",sub:"SSD1306 I2C",x:47,y:12,w:24,h:34,
         desc:"顯示温濕度與表情。仿真產物：25.0C / 50%（重建幀，非像素抓幀）。",
         pins:"SDA → GPIO8 · SCL → GPIO9\nVCC → 3V3 · GND → GND",
         part:"0.96寸 OLED 显示屏",bomKey:"OLED",steps:[2,5]},
        {id:"mic",no:3,side:"front",name:"INMP441 麥克風",sub:"I2S 數字麥",x:75,y:12,w:19,h:28,
         desc:"拾音輸入。L/R 接地選左聲道，與功放同聲道時隙，固件單聲道收發。",
         pins:"SCK → GPIO5 · WS → GPIO6 · SD → GPIO7\nVDD → 3V3 · GND/L/R → GND（左聲道）",
         part:"INMP441 麦克风模块",bomKey:"INMP441",steps:[3]},
        {id:"amp",no:4,side:"front",name:"MAX98357A 功放",sub:"I2S D類功放",x:75,y:47,w:19,h:28,
         desc:"音頻輸出。5V 供電音量餘量更大；GAIN 懸空為默認增益；OUT+/OUT− 接喇叭、都不接地。",
         pins:"BCLK → GPIO5 · LRC → GPIO6 · DIN → GPIO10\nVIN → 5V · SD_MODE 拉高（左聲道）· OUT± → 喇叭",
         part:"MAX98357 功放模块",bomKey:"MAX98357",steps:[3]},
        {id:"dht",no:5,side:"front",name:"DHT22 温濕度",sub:"單總線",x:47,y:55,w:18,h:30,
         desc:"環境温濕度採集，OLED 顯示與語音播報的數據來源。仿真串口 temp:25.00 hum:50.00。",
         pins:"DATA → GPIO4 · VCC → 3V3 · GND → GND",
         part:"DHT22 温湿度传感器",bomKey:"DHT",steps:[2]},
        {id:"spk",no:6,side:"front",name:"小喇叭",sub:"4–8Ω 帶腔體",x:56,y:82,w:22,h:15,
         desc:"功放輸出負載。帶腔體的小喇叭音質明顯好於裸喇叭；兩線都不接地，注意正負極。",
         pins:"OUT+ / OUT− ← MAX98357A（差分輸出）",
         part:"小喇叭",bomKey:"喇叭",steps:[3]},
        {id:"pwr",no:7,side:"back",name:"18650 + TP4056",sub:"供電與充電",x:10,y:22,w:38,h:34,
         desc:"電池供電與充電管理。供電走線單獨確認，通電前萬用表測 VCC-GND 不短路。",
         pins:"TP4056 OUT → 主控 5V/3V3（按板子供電口）\n充電口 USB · 與主控共地",
         part:"18650 锂电池+TP4056 充电模块",bomKey:"18650",steps:[4]},
        {id:"solder",no:8,side:"back",name:"排針焊點",sub:"轉正式裝配",x:56,y:20,w:34,h:40,
         desc:"麵包板驗證通過後，排針與電源座焊到洞洞板/轉接板。烙鐵 320–350℃，每點 2–3 秒，焊完查虛焊/連錫。",
         pins:"焊接順序：先低後高 · 先電源後信號\n焊後檢查：虛焊 / 連錫 / VCC-GND 短路",
         part:"杜邦线",bomKey:"",steps:[4]},
        {id:"usb",no:9,side:"back",name:"USB-C 接口",sub:"燒錄 / 供電",x:14,y:68,w:24,h:16,
         desc:"固件燒錄與 USB 供電。避開 GPIO19/20（USB）、43/44（串口）等保留腳。",
         pins:"USB D-/D+ = GPIO19/20（保留，勿佔用）",
         part:"",bomKey:"",steps:[2]}
      ]
    }
  };
  /* 真 GLB 模型查看器：model-viewer 懶加載，熱點/索引/BOM/組裝步驟聯動 */
  /* model-viewer 自託管優先（unpkg 在國內常掛死致 3D 全空白），CDN 兜底，每源 8 秒超時 */
  function mvSources() {
    var local = (typeof CFG !== "undefined" && CFG.asset === "site")
      ? "assets/hardware/model-viewer.min.js" : "assets/model-viewer.min.js";
    return [local,
      "https://cdn.jsdelivr.net/npm/@google/model-viewer@3.5.0/dist/model-viewer.min.js",
      "https://unpkg.com/@google/model-viewer@3.5.0/dist/model-viewer.min.js"];
  }
  function loadModelViewer(cb) {
    if (window.customElements && customElements.get("model-viewer")) { cb(true); return; }
    if (window.__mvLoading) { window.__mvLoading.push(cb); return; }
    window.__mvLoading = [cb];
    var srcs = mvSources(), i = 0;
    function done(ok) { var q = window.__mvLoading || []; window.__mvLoading = null;
      q.forEach(function (f) { f(ok); }); }
    function tryNext() {
      if (window.customElements && customElements.get("model-viewer")) { done(true); return; }
      if (i >= srcs.length) { done(false); return; }
      var s = document.createElement("script"); s.type = "module"; s.src = srcs[i++];
      var settled = false;
      var timer = setTimeout(function () { if (!settled) { settled = true; s.remove(); tryNext(); } }, 8000);
      s.onload = function () { if (settled) return; settled = true; clearTimeout(timer);
        if (window.customElements && customElements.get("model-viewer")) done(true); else tryNext(); };
      s.onerror = function () { if (settled) return; settled = true; clearTimeout(timer); tryNext(); };
      document.head.appendChild(s);
    }
    tryNext();
  }
  window.__loadModelViewer = loadModelViewer;
  /* 空閒時預加載，點 3D 查看不用等組件下載 */
  if (window.requestIdleCallback) requestIdleCallback(function () { loadModelViewer(function () {}); }, { timeout: 4000 });
  else setTimeout(function () { loadModelViewer(function () {}); }, 2500);
  function modelUrl(file) {
    return CFG.asset === "site" ? "assets/hardware/models/" + String(file).split("/").pop() : file;
  }
  function mvHotspots(hots) {
    return hots.map(function (h) {
      var p = h.posMm || [0, 5, 0];
      return '<button type="button" class="mv-hot" slot="hotspot-' + esc(h.id) +
        '" data-bv-hot="' + esc(h.id) + '" data-position="' +
        (p[0] / 1000) + " " + (p[1] / 1000) + " " + (p[2] / 1000) +
        '" data-normal="0 ' + (h.side === "back" ? -1 : 1) + ' 0" aria-label="查看組件：' +
        esc(h.name) + '">' + h.no + "</button>";
    }).join("");
  }
  function boardViewerHtml(idea) {
    var cfg = BOARD_VIEWERS[idea.id];
    if (!cfg) return "";
    var model = (CFG.models || {})["xiaozhi-assembly"];
    var posById = {};
    if (model) model.hotspots.forEach(function (h) { posById[h.id] = h.posMm; });
    cfg.components.forEach(function (c) { c.posMm = posById[c.id] || [0, 8, 0]; });
    function indexGroup(side, label) {
      return "<h5>" + label + "</h5>" + cfg.components
        .filter(function (c) { return c.side === side; })
        .map(function (c) {
          return '<button type="button" data-bv-hot="' + c.id + '"><span class="no">' + c.no +
            "</span>" + esc(c.name) + "</button>";
        }).join("");
    }
    var stage = model
      ? '<model-viewer class="bv-mv" data-bv-mv src="' + esc(modelUrl(model.file)) +
        '" alt="桌面 AI 助手整機 3D 重建模型" camera-controls touch-action="pan-y" ' +
        'camera-orbit="-35deg 62deg auto" min-camera-orbit="auto 8deg auto" max-camera-orbit="auto 172deg auto" ' +
        'shadow-intensity="0.7" environment-image="neutral" loading="lazy" reveal="auto">' +
        mvHotspots(cfg.components) +
        '<div class="bv-loading" slot="poster">正在加載真 3D 模型（' +
        Math.round(model.bytes / 1024) + ' KB）…</div></model-viewer>'
      : '<div class="bv-loading">模型數據缺失</div>';
    return '<h4>整機 3D / 熱點查看器</h4><div class="bv" data-bv="' + idea.id + '">' +
      '<div class="bv-head"><b>' + esc(cfg.title) + '</b><span class="bv-tag">真 GLB 模型 · 拖動旋轉 · 雙指縮放</span>' +
      '<span class="bv-tools">' +
      '<button type="button" data-bv-act="flip">翻轉背面</button>' +
      '<button type="button" data-bv-act="spin" aria-pressed="false">自動旋轉</button>' +
      '<button type="button" data-bv-act="zoomout" aria-label="縮小">−</button>' +
      '<button type="button" data-bv-act="zoomin" aria-label="放大">+</button>' +
      '<button type="button" data-bv-act="reset">總覽</button></span></div>' +
      '<div class="bv-stage" data-bv-stage>' + stage +
      '<span class="bv-hint">點編號熱點看參數與接線</span></div>' +
      '<div class="bv-body"><div class="bv-index">' + indexGroup("front", "正面組件") +
      indexGroup("back", "背面組件") + '</div><div class="bv-detail" data-bv-detail></div></div>' +
      '<div class="bv-note">3D 重建示意、非官方渲染：主控按樂鑫 ESP32-S3-DevKitC-1 參考設計尺寸，' +
      "模塊按模板、喇叭/18650 為形狀示意件，按接線座標拼裝；參數與接線以接線圖 / BOM 為準。" +
      "交互形式靈感來自瀏覽器內硬件説明書式查看器，自寫實現。仿真由 iterx 驅動（Apache-2.0）。</div></div>";
  }
  function initBoardViewer(root, idea) {
    var cfg = BOARD_VIEWERS[idea.id];
    var box = root.querySelector("[data-bv]");
    if (!cfg || !box) return;
    var mv = box.querySelector("[data-bv-mv]"),
        detail = box.querySelector("[data-bv-detail]");
    var flipped = false, theta = -35, phi = 62, radius = null;
    loadModelViewer(function (ok) {
      if (!ok && mv) mv.outerHTML = '<div class="bv-loading">3D 組件加載失敗（網絡），' +
        '可看下方組件索引與接線圖；靜態圖見仿真產物。</div>';
    });
    function orbit() {
      if (!mv) return;
      mv.cameraOrbit = theta + "deg " + phi + "deg " + (radius ? radius + "m" : "auto");
    }
    function select(id, opts) {
      opts = opts || {};
      var c = cfg.components.filter(function (x) { return x.id === id; })[0];
      if (!c) return;
      box.querySelectorAll("[data-bv-hot]").forEach(function (el) {
        el.classList.toggle("sel", el.dataset.bvHot === id);
      });
      detail.innerHTML = "<h4>" + c.no + " · " + esc(c.name) + "</h4><p>" + esc(c.desc) + "</p>" +
        '<p class="pins">' + esc(c.pins) + "</p>" +
        (c.part ? '<p><button type="button" class="part-link" data-part-search="' + esc(c.part) +
          '" style="color:#2dd4bf">在價格冊查看：' + esc(c.part) + " →</button></p>" : "");
      if (!opts.keepFace && ((c.side === "back") !== flipped)) flip();
      highlightBom(c);
    }
    function highlightBom(c) {
      root.querySelectorAll(".bom-table tbody tr.bom-row").forEach(function (tr) {
        tr.classList.toggle("bv-row-hot",
          !!c.bomKey && tr.textContent.indexOf(c.bomKey) !== -1);
      });
    }
    function flip() {
      flipped = !flipped;
      phi = flipped ? 118 : 62; theta += 180; orbit();
    }
    box.querySelectorAll("[data-bv-hot]").forEach(function (el) {
      el.addEventListener("click", function (e) {
        e.stopPropagation(); select(el.dataset.bvHot);
      });
    });
    box.querySelectorAll("[data-bv-act]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var act = btn.dataset.bvAct;
        if (act === "flip") flip();
        else if (act === "reset") { theta = -35; phi = flipped ? 118 : 62; radius = null; orbit(); }
        else if (act === "zoomin" || act === "zoomout") {
          if (mv && mv.getCameraOrbit) {
            var o = mv.getCameraOrbit();
            radius = Math.max(0.03, o.radius * (act === "zoomin" ? 0.78 : 1.28));
            theta = o.theta * 180 / Math.PI; phi = o.phi * 180 / Math.PI;
          }
          orbit();
        } else if (act === "spin" && mv) {
          var on = !mv.autoRotate;
          mv.autoRotate = on;
          btn.setAttribute("aria-pressed", String(on));
        }
      });
    });
    root.querySelectorAll(".bom-table tbody tr.bom-row").forEach(function (tr) {
      var hit = cfg.components.filter(function (c) {
        return c.bomKey && tr.textContent.indexOf(c.bomKey) !== -1;
      })[0];
      if (!hit) return;
      tr.title = "在查看器中定位：" + hit.name;
      tr.addEventListener("mouseenter", function () { select(hit.id, {keepFace: true}); });
      tr.addEventListener("click", function (e) {
        if (e.target.closest("a,button")) return;
        select(hit.id);
        box.scrollIntoView({behavior: "smooth", block: "center"});
      });
    });
    root.querySelectorAll(".asm-steps li").forEach(function (li, i) {
      li.title = "點擊在查看器中亮起本步組件";
      li.addEventListener("click", function () {
        root.querySelectorAll(".asm-steps li").forEach(function (x) {
          x.classList.toggle("bv-step-sel", x === li);
        });
        var lit = cfg.components.filter(function (c) {
          return (c.steps || []).indexOf(i + 1) !== -1;
        });
        box.querySelectorAll(".mv-hot").forEach(function (h) {
          h.classList.toggle("step-lit",
            lit.some(function (c) { return c.id === h.dataset.bvHot; }));
        });
        if (lit[0]) select(lit[0].id);
        box.scrollIntoView({behavior: "smooth", block: "center"});
      });
    });
    select("mcu", {keepFace: true});
  }
  function simContent(idea, rec) {
    var badgeCls = idea.simStatus === "sim_passed" ? "pass" : idea.simStatus === "unverified" ? "" : "mid";
    var html = '<p style="margin:12px 0 0"><span class="sim-badge ' + badgeCls + '">' +
      esc(SIM_LABEL[idea.simStatus]) + (idea.simCheckedAt ? " · " + esc(idea.simCheckedAt) : "") + "</span></p>";
    html += boardViewerHtml(idea);
    if (!rec) {
      html += idea.simStatus === "unverified"
        ? '<p class="muted" style="margin-top:10px">未驗證，待建 iterx 項目。仿真驗邏輯與接線，' +
          "未通過前不進採購清單（採購閘門）。</p>"
        : '<p class="muted" style="margin-top:10px">' + esc(idea.simNote || SIM_LABEL[idea.simStatus]) + "</p>";
      html += '<h4>原理圖 / 接線圖</h4><p class="muted">接線圖待補充（仿真後生成）。</p>';
      return html;
    }
    if (idea.simNote || rec.resultNote)
      html += '<p class="pre" style="margin-top:10px">' + esc(idea.simNote || rec.resultNote) + "</p>";
    var a = rec.artifacts;
    if (a) {
      var kb = function (n) { return (n / 1024).toFixed(0) + " KB"; };
      html += '<div class="sim-chips">' + a.stages.map(function (s) {
        return '<span class="sim-badge pass">✓ ' + esc(s.name) + " · " + s.seconds + "s</span>";
      }).join("") + "</div>";
      html += '<p class="muted">編譯產物：固件 ' + kb(a.build.firmwareBytes) + " · Flash " +
        kb(a.build.flashUsed) + "/" + kb(a.build.flashMax) + "（" + a.build.flashPercent + "%）· RAM " +
        kb(a.build.ramUsed) + "/" + kb(a.build.ramMax) + "（" + a.build.ramPercent + "%）· " +
        esc(a.build.fqbn) + "<br>仿真工具：" + esc(a.tool) + " · " + esc(a.date) + "</p>";
      if (a.oled && a.oled.gif)
        html += '<figure class="fig dark"><button type="button" data-lightbox="' + esc(simImg(a.oled.gif)) +
          '" aria-label="放大查看 OLED 仿真幀動圖"><img src="' + esc(simImg(a.oled.gif)) +
          '" alt="OLED 仿真幀動圖（按繪製事件重建）" loading="lazy"></button>' +
          "<figcaption>OLED 屏幕（幀動圖，點擊放大）。" + esc(a.oled.note || "") + "</figcaption></figure>";
    }
    var wiring = (a && a.wiring) || rec.wiringImage;
    html += "<h4>原理圖 / 接線圖</h4>";
    if (wiring)
      html += '<figure class="fig"><button type="button" data-lightbox="' + esc(simImg(wiring)) +
        '" aria-label="放大查看接線圖"><img src="' + esc(simImg(wiring)) + '" alt="' +
        esc(rec.ideaTitle || idea.title) + ' 接線圖" loading="lazy"></button>' +
        "<figcaption>接線圖（iterx render，點擊放大）。</figcaption></figure>";
    else html += '<p class="muted">接線圖待補充（仿真後生成）。</p>';
    if (rec.screenOutput)
      html += '<h4>屏幕 / 串口輸出</h4><pre class="serial">' + esc(rec.screenOutput) + "</pre>";
    if (a) {
      html += '<h4>仿真過程時間線</h4><ol class="timeline">' + a.timeline.map(function (t) {
        return "<li><b>" + esc(t.t) + "</b> " + esc(t.event) + "</li>";
      }).join("") + "</ol>";
      html += '<h4>串口日誌</h4><pre class="serial">' + esc(a.serial.join("\n")) + "</pre>";
      html += '<p class="muted" style="margin-top:10px">邊界：' + esc(a.boundary) + "</p>";
    }
    return html;
  }
  /* ---------- 參數化外殼生成（組裝子步） ----------
     靈感來自 Claude 3D Builds 的參數化建模思路（改參數即重算模型並導出打印文件），
     本實現為自寫：結構盒體拼裝（帶開口的面板分解為長方體集合），純前端生成
     binary STL / 3MF（store-only zip + CRC32 自寫），不引入新 CDN。
     共享規格：boardL=57.15、boardW=27.94（ESP32-S3 N16R8 裸板尺寸（同版式公開規格））、wall=2.0、gap=1.0、
     innerH=24；公差檔 loose/normal/tight 間隙修正 +0.3/0/-0.2；
     outerL=boardL+20+2*gap+2*wall，outerW=boardW+30+2*gap+2*wall，總高=2*wall+innerH。 */
  var ENC_TOL = {loose: 0.3, normal: 0, tight: -0.2};
  var ENC_TOL_LABEL = {loose: "寬鬆", normal: "標準", tight: "緊配"};
  function encFmt(v, n) { return (+v).toFixed(n == null ? 1 : n); }
  function enclosureHtml(idea) {
    if (idea.id !== 1)
      return '<p class="enc-note">參數化外殼：外殼模板待適配（板類模板批量中）。' +
        "當前僅「桌面 AI 小助手」已接入 ESP32-S3 板類模板。</p>";
    function row(key, label, min, max, step, val) {
      return '<div class="enc-row"><label for="enc-' + key + '">' + label + "</label>" +
        '<input type="range" id="enc-' + key + '" data-enc-range="' + key + '" min="' + min +
        '" max="' + max + '" step="' + step + '" value="' + val + '" aria-label="' + label + '">' +
        '<input type="number" data-enc-num="' + key + '" min="' + min + '" max="' + max +
        '" step="' + step + '" value="' + val + '" aria-label="' + label + '（mm）"></div>';
    }
    return '<div class="enc" data-enc>' +
      "<h4>子步 · 參數化外殼生成（3D 打印）</h4>" +
      '<p class="enc-sub">按 ESP32-S3 N16R8 裸板尺寸（同版式公開規格） 57.15 × 27.94 mm 參數化生成底殼 + 上蓋：' +
      "底板、四壁（前壁 USB 開口 12 × 6、側壁散熱槽）、上蓋（OLED 窗 28 × 16、喇叭槽、拾音孔）、" +
      "4 螺絲柱與板定位筋。改參數即聯動重算尺寸、耗材與打印校驗，預覽可拖動旋轉。" +
      "參數化思路靈感來自 Claude 3D Builds，自寫實現，未使用其代碼或模型。</p>" +
      '<div class="enc-grid"><div class="enc-ctl">' +
      row("wall", "壁厚", 1.2, 3.6, 0.2, 2.0) +
      row("gap", "裝配間隙", 0.4, 2.5, 0.1, 1.0) +
      row("innerH", "內高", 16, 40, 1, 24) +
      row("explode", "爆炸間距", 0, 34, 1, 18) +
      '<div class="enc-tol"><label for="enc-tol">公差檔位</label>' +
      '<select id="enc-tol" data-enc-tol>' +
      '<option value="loose">寬鬆 loose（間隙 +0.3，首打/未校準）</option>' +
      '<option value="normal" selected>標準 normal（間隙 ±0）</option>' +
      '<option value="tight">緊配 tight（間隙 −0.2，已校準）</option></select></div>' +
      '<div class="enc-board">' +
      '<div><label for="enc-boardL">板長 boardL（mm）</label>' +
      '<input type="number" id="enc-boardL" data-enc-num="boardL" min="40" max="90" step="0.01" value="57.15"></div>' +
      '<div><label for="enc-boardW">板寬 boardW（mm）</label>' +
      '<input type="number" id="enc-boardW" data-enc-num="boardW" min="18" max="45" step="0.01" value="27.94"></div></div>' +
      '<p class="enc-fine">外形公式：長 = 板長 + 20 + 2×有效間隙 + 2×壁厚；寬 = 板寬 + 30 + 2×有效間隙 + 2×壁厚；' +
      "總高 = 2×壁厚 + 內高。有效間隙 = 裝配間隙 + 公差修正。導出為打印姿態：底殼開口朝上，上蓋翻面平放（外表面貼牀）。</p>" +
      '</div><div><div class="enc-stats" data-enc-stats></div>' +
      '<ul class="enc-checks" data-enc-checks></ul></div></div>' +
      '<div class="enc-stage"><canvas data-enc-canvas width="900" height="600" ' +
      'aria-label="外殼三維預覽，拖動可旋轉"></canvas>' +
      '<div class="enc-legend"><span><i class="enc-dot" style="background:#0b7a6e"></i>底殼</span>' +
      '<span><i class="enc-dot" style="background:#d98a1f"></i>上蓋（爆炸視圖）</span>' +
      "<span>拖動旋轉 · 尺寸為合蓋外形</span>" +
      '<button type="button" data-enc-reset>重置視角</button></div></div>' +
      '<div class="enc-dl">' +
      '<button type="button" data-enc-dl="base-stl">下載底殼 STL</button>' +
      '<button type="button" data-enc-dl="lid-stl">下載上蓋 STL</button>' +
      '<button type="button" class="ghost" data-enc-dl="both-stl">合併 STL（並排）</button>' +
      '<button type="button" class="ghost" data-enc-dl="both-3mf">3MF（雙對象）</button></div>' +
      '<p class="enc-fine">校驗與耗材為粗估（PLA、殼體為主、約 85% 有效體積），非工業認證；' +
      "首打建議先打底殼試裝主板與 USB 對位，再打上蓋。螺絲柱孔徑約 2.2 mm，按 M3 自攻螺絲預留，勿用力過猛。</p></div>";
  }
  function encCompute(p) {
    var corr = ENC_TOL[p.tol] || 0;
    var gapEff = Math.max(0.1, p.gap + corr);
    return {boardL: p.boardL, boardW: p.boardW, wall: p.wall, gap: p.gap, gapEff: gapEff,
      innerH: p.innerH, tol: p.tol, corr: corr, explode: p.explode,
      L: p.boardL + 20 + 2 * gapEff + 2 * p.wall,
      W: p.boardW + 30 + 2 * gapEff + 2 * p.wall,
      H: 2 * p.wall + p.innerH};
  }
  function encBox(list, x0, y0, z0, x1, y1, z1) {
    if (x1 - x0 > 0.01 && y1 - y0 > 0.01 && z1 - z0 > 0.01)
      list.push({x0: x0, y0: y0, z0: z0, x1: x1, y1: y1, z1: z1});
  }
  /* 帶矩形開口的面板分解：沿 u 向切條，每條內扣掉開口的 v 區間，
     得到無布爾運算的長方體集合，開口真實貫通。axis 為面板法向。 */
  function encPanel(list, axis, f0, f1, u0, u1, v0, v1, holes) {
    var cuts = [u0, u1];
    holes.forEach(function (h) {
      cuts.push(Math.max(u0, Math.min(u1, h[0])), Math.max(u0, Math.min(u1, h[2])));
    });
    cuts = cuts.sort(function (a, b) { return a - b; })
      .filter(function (v, i, a) { return i === 0 || v - a[i - 1] > 1e-6; });
    for (var i = 0; i + 1 < cuts.length; i++) {
      var a = cuts[i], b = cuts[i + 1], mid = (a + b) / 2, segs = [[v0, v1]];
      holes.forEach(function (h) {
        if (mid <= h[0] || mid >= h[2]) return;
        var next = [];
        segs.forEach(function (s) {
          if (h[1] > s[0]) next.push([s[0], Math.min(s[1], h[1])]);
          if (h[3] < s[1]) next.push([Math.max(s[0], h[3]), s[1]]);
        });
        segs = next;
      });
      segs.forEach(function (s) {
        if (axis === "y") encBox(list, a, f0, s[0], b, f1, s[1]);
        else if (axis === "x") encBox(list, f0, a, s[0], f1, b, s[1]);
        else encBox(list, a, s[0], f0, b, s[1], f1);
      });
    }
  }
  function encGeometry(c) {
    var L = c.L, W = c.W, wall = c.wall, zTop = wall + c.innerH;
    var base = [], lid = [];
    /* 底殼：底板 + 四壁 */
    encBox(base, 0, 0, 0, L, W, wall);
    var usbCx = L / 2;
    encPanel(base, "y", 0, wall, 0, L, wall, zTop,
      [[usbCx - 6, wall + 1.5, usbCx + 6, wall + 7.5]]);            /* 前壁 USB 12×6 */
    encPanel(base, "y", W - wall, W, 0, L, wall, zTop, []);          /* 後壁 */
    var ventLen = Math.min(32, (W - 2 * wall) * 0.55), ventCx = W / 2, vents = [];
    for (var vi = 0; vi < 4; vi++) {
      var vz = wall + c.innerH * 0.34 + vi * (c.innerH * 0.15);
      vents.push([ventCx - ventLen / 2, vz, ventCx + ventLen / 2, vz + 2.6]);
    }
    encPanel(base, "x", 0, wall, wall, W - wall, wall, zTop, vents); /* 左壁散熱槽 */
    encPanel(base, "x", L - wall, L, wall, W - wall, wall, zTop, vents);
    /* 4 螺絲柱（方柱 + 2.2 方孔，M3 自攻預留） */
    var posts = [[8, 8], [L - 8, 8], [8, W - 8], [L - 8, W - 8]];
    posts.forEach(function (pt) {
      var cx = pt[0], cy = pt[1];
      encBox(base, cx - 3, cy - 3, wall, cx - 1.1, cy + 3, zTop);
      encBox(base, cx + 1.1, cy - 3, wall, cx + 3, cy + 3, zTop);
      encBox(base, cx - 1.1, cy - 3, wall, cx + 1.1, cy - 1.1, zTop);
      encBox(base, cx - 1.1, cy + 1.1, wall, cx + 1.1, cy + 3, zTop);
    });
    /* 主板定位筋：兩條長軌 + 兩端擋塊（中部留走線口）+ 喇叭/電池區分隔筋 */
    var bx = (L - c.boardL) / 2, by = wall + c.gapEff + 4;
    encBox(base, bx, by - 1.6, wall, bx + c.boardL, by, wall + 3);
    encBox(base, bx, by + c.boardW, wall, bx + c.boardL, by + c.boardW + 1.6, wall + 3);
    [bx - 1.6, bx + c.boardL].forEach(function (ex) {
      encBox(base, ex, by, wall, ex + 1.6, by + c.boardW / 2 - 7, wall + 3);
      encBox(base, ex, by + c.boardW / 2 + 7, wall, ex + 1.6, by + c.boardW, wall + 3);
    });
    var divY = Math.min(W - wall - 8, by + c.boardW + 7);
    if (divY > by + c.boardW + 3)
      encBox(base, wall + 10, divY, wall, L - wall - 10, divY + 1.6, wall + 4);
    /* 上蓋：蓋板（OLED 窗 / 喇叭槽 / 拾音孔 / 螺絲孔）+ 內側定位唇邊 */
    var holes = [];
    var oledX = Math.max(11, Math.min(16, L * 0.16));
    var oledY = Math.max(9, Math.min(W - 25, by + (c.boardW - 16) / 2));
    holes.push([oledX, oledY, oledX + 28, oledY + 16]);              /* OLED 窗 28×16 */
    var spkLen = Math.min(20, L * 0.26), spkX = L - 12 - spkLen;
    var spkY0 = Math.max(oledY + 18, W - 33);
    for (var si = 0; si < 5; si++)
      holes.push([spkX, spkY0 + si * 4.6, spkX + spkLen, spkY0 + si * 4.6 + 2.4]);
    var micX = L - 19, micY = 12;                                     /* 拾音孔（十字近似 Ø3） */
    holes.push([micX - 0.75, micY - 1.5, micX + 0.75, micY + 1.5]);
    holes.push([micX - 1.5, micY - 0.75, micX + 1.5, micY + 0.75]);
    posts.forEach(function (pt) {
      holes.push([pt[0] - 1.7, pt[1] - 1.7, pt[0] + 1.7, pt[1] + 1.7]);
    });
    encPanel(lid, "z", zTop, c.H, 0, L, 0, W, holes);
    var lip = wall + 0.4, lipH = Math.min(4, c.innerH * 0.3);
    encBox(lid, lip, lip, zTop - lipH, lip + 1.6, W - lip, zTop);
    encBox(lid, L - lip - 1.6, lip, zTop - lipH, L - lip, W - lip, zTop);
    encBox(lid, lip + 1.6, lip, zTop - lipH, L - lip - 1.6, lip + 1.6, zTop);
    encBox(lid, lip + 1.6, W - lip - 1.6, zTop - lipH, L - lip - 1.6, W - lip, zTop);
    return {base: base, lid: lid};
  }
  function encVolume(boxes) {
    return boxes.reduce(function (s, b) {
      return s + (b.x1 - b.x0) * (b.y1 - b.y0) * (b.z1 - b.z0);
    }, 0) / 1000; /* cm³ */
  }
  function encBoxTris(b, part, tf) {
    var p = [[b.x0, b.y0, b.z0], [b.x1, b.y0, b.z0], [b.x1, b.y1, b.z0], [b.x0, b.y1, b.z0],
             [b.x0, b.y0, b.z1], [b.x1, b.y0, b.z1], [b.x1, b.y1, b.z1], [b.x0, b.y1, b.z1]]
      .map(tf);
    var faces = [[0, 2, 1], [0, 3, 2], [4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4],
                 [2, 3, 7], [2, 7, 6], [0, 4, 7], [0, 7, 3], [1, 2, 6], [1, 6, 5]];
    return faces.map(function (f) {
      return {part: part, pts: [p[f[0]], p[f[1]], p[f[2]]]};
    });
  }
  function encTris(c, geo, mode) {
    /* mode: preview（爆炸）/ base / lid（翻面）/ both（並排打印姿態） */
    var out = [];
    if (mode !== "lid")
      geo.base.forEach(function (b) {
        out = out.concat(encBoxTris(b, "base", function (pt) { return pt.slice(); }));
      });
    if (mode !== "base")
      geo.lid.forEach(function (b) {
        out = out.concat(encBoxTris(b, "lid", function (pt) {
          if (mode === "preview") return [pt[0], pt[1], pt[2] + c.explode];
          var x = pt[0] + (mode === "both" ? c.L + 8 : 0);
          return [x, c.W - pt[1], c.H - pt[2]]; /* 繞 X 軸翻面，外表面貼牀 */
        }));
      });
    return out;
  }
  function encNormal(t) {
    var a = t.pts[0], b = t.pts[1], d = t.pts[2];
    var ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2];
    var vx = d[0] - a[0], vy = d[1] - a[1], vz = d[2] - a[2];
    var nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    var len = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
    return [nx / len, ny / len, nz / len];
  }
  function encStlBlob(tris) {
    var buf = new ArrayBuffer(84 + tris.length * 50);
    var dv = new DataView(buf);
    var head = "Open Hardware Workshop parametric enclosure (self-written generator)";
    for (var i = 0; i < Math.min(80, head.length); i++) dv.setUint8(i, head.charCodeAt(i));
    dv.setUint32(80, tris.length, true);
    tris.forEach(function (t, ti) {
      var o = 84 + ti * 50, n = encNormal(t);
      [n[0], n[1], n[2]].concat(t.pts[0], t.pts[1], t.pts[2]).forEach(function (v, vi) {
        dv.setFloat32(o + vi * 4, v, true);
      });
      dv.setUint16(o + 48, 0, true);
    });
    return new Blob([buf], {type: "model/stl"});
  }
  var ENC_CRC_TABLE = null;
  function encCrc32(bytes) {
    if (!ENC_CRC_TABLE) {
      ENC_CRC_TABLE = [];
      for (var n = 0; n < 256; n++) {
        var v = n;
        for (var k = 0; k < 8; k++) v = (v & 1) ? (0xEDB88320 ^ (v >>> 1)) : (v >>> 1);
        ENC_CRC_TABLE[n] = v >>> 0;
      }
    }
    var crc = 0xFFFFFFFF;
    for (var i = 0; i < bytes.length; i++)
      crc = ENC_CRC_TABLE[(crc ^ bytes[i]) & 0xFF] ^ (crc >>> 8);
    return (crc ^ 0xFFFFFFFF) >>> 0;
  }
  function encZipStore(files) {
    /* store-only zip：本地頭 + 中央目錄 + EOCD，無壓縮 */
    var enc = new TextEncoder(), chunks = [], central = [], offset = 0;
    files.forEach(function (f) {
      var name = enc.encode(f.name), data = enc.encode(f.text), crc = encCrc32(data);
      var lh = new DataView(new ArrayBuffer(30));
      lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true);
      lh.setUint16(6, 0x0800, true); /* UTF-8 文件名 */
      lh.setUint16(8, 0, true);      /* store */
      lh.setUint16(10, 0, true); lh.setUint16(12, 0x21, true); /* 1980-01-01 */
      lh.setUint32(14, crc, true);
      lh.setUint32(18, data.length, true); lh.setUint32(22, data.length, true);
      lh.setUint16(26, name.length, true); lh.setUint16(28, 0, true);
      chunks.push(new Uint8Array(lh.buffer), name, data);
      var ch = new DataView(new ArrayBuffer(46));
      ch.setUint32(0, 0x02014b50, true); ch.setUint16(4, 20, true); ch.setUint16(6, 20, true);
      ch.setUint16(8, 0x0800, true); ch.setUint16(10, 0, true);
      ch.setUint16(12, 0, true); ch.setUint16(14, 0x21, true);
      ch.setUint32(16, crc, true);
      ch.setUint32(20, data.length, true); ch.setUint32(24, data.length, true);
      ch.setUint16(28, name.length, true);
      ch.setUint32(42, offset, true);
      central.push(new Uint8Array(ch.buffer), name);
      offset += 30 + name.length + data.length;
    });
    var cdSize = central.reduce(function (s, x) { return s + x.length; }, 0);
    var eo = new DataView(new ArrayBuffer(22));
    eo.setUint32(0, 0x06054b50, true);
    eo.setUint16(8, files.length, true); eo.setUint16(10, files.length, true);
    eo.setUint32(12, cdSize, true); eo.setUint32(16, offset, true);
    return new Blob(chunks.concat(central, [new Uint8Array(eo.buffer)]),
      {type: "model/3mf"});
  }
  function encMeshXml(tris) {
    var index = {}, verts = [], faces = [];
    tris.forEach(function (t) {
      var ids = t.pts.map(function (pt) {
        var key = pt.map(function (v) { return v.toFixed(3); }).join(",");
        if (!(key in index)) { index[key] = verts.length; verts.push(pt); }
        return index[key];
      });
      faces.push(ids);
    });
    return "<mesh><vertices>" + verts.map(function (v) {
        return '<vertex x="' + v[0].toFixed(3) + '" y="' + v[1].toFixed(3) +
          '" z="' + v[2].toFixed(3) + '"/>';
      }).join("") + "</vertices><triangles>" + faces.map(function (f) {
        return '<triangle v1="' + f[0] + '" v2="' + f[1] + '" v3="' + f[2] + '"/>';
      }).join("") + "</triangles></mesh>";
  }
  function enc3mfBlob(c, geo) {
    var baseTris = encTris(c, geo, "base"), lidTris = encTris(c, geo, "lid");
    var model = '<?xml version="1.0" encoding="UTF-8"?>\n' +
      '<model unit="millimeter" xml:lang="zh-CN" ' +
      'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02">' +
      '<metadata name="Title">桌面 AI 小助手參數化外殼</metadata>' +
      '<metadata name="Description">底殼與上蓋雙對象，上蓋已翻面為打印姿態並排放置。' +
      "參數 wall=" + c.wall + " gap=" + c.gap + " innerH=" + c.innerH + " tol=" + c.tol +
      '</metadata><resources>' +
      '<object id="1" name="base" type="model">' + encMeshXml(baseTris) + "</object>" +
      '<object id="2" name="lid" type="model">' + encMeshXml(lidTris) + "</object>" +
      '</resources><build><item objectid="1"/>' +
      '<item objectid="2" transform="1 0 0 0 1 0 0 0 1 ' + (c.L + 8).toFixed(2) + ' 0 0"/>' +
      "</build></model>";
    return encZipStore([
      {name: "[Content_Types].xml", text: '<?xml version="1.0" encoding="UTF-8"?>\n' +
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">' +
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>' +
        '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>'},
      {name: "_rels/.rels", text: '<?xml version="1.0" encoding="UTF-8"?>\n' +
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' +
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" ' +
        'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>'},
      {name: "3D/3dmodel.model", text: model}]);
  }
  function encDownload(blob, name) {
    var url = URL.createObjectURL(blob), a = document.createElement("a");
    a.href = url; a.download = name;
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }
  function encChecks(c, vol) {
    var out = [];
    function add(level, text) { out.push({level: level, text: text}); }
    if (c.wall < 1.6) add("warn", "壁厚 " + encFmt(c.wall) + " mm 偏薄：0.4 噴嘴不足 4 道線寬，建議 ≥1.6 mm。");
    else if (c.wall > 3) add("warn", "壁厚 " + encFmt(c.wall) + " mm 偏厚：耗材與翹曲風險上升，一般 2.0 mm 足夠。");
    else add("ok", "壁厚 " + encFmt(c.wall) + " mm：約 " + Math.round(c.wall / 0.4) + " 道 0.4 線寬，可整道打印。");
    if (c.gapEff < 0.5) add("warn", "有效間隙 " + encFmt(c.gapEff, 2) + " mm 偏緊：主板/唇邊可能裝不進，先打公差片驗證。");
    else if (c.gapEff > 2) add("warn", "有效間隙 " + encFmt(c.gapEff, 2) + " mm 偏大：主板會晃動，靠定位筋與螺絲柱限位。");
    else add("ok", "有效間隙 " + encFmt(c.gapEff, 2) + " mm（" + ENC_TOL_LABEL[c.tol] + "檔修正 " +
      (c.corr > 0 ? "+" : "") + c.corr + "）：常規 FDM 可裝配。");
    if (c.tol === "tight") add("warn", "緊配檔：僅適合已做流量/尺寸校準的打印機，首打請用寬鬆檔。");
    if (c.innerH < 18) add("warn", "內高 " + c.innerH + " mm 偏矮：OLED 排線、喇叭腔體與電池疊放空間緊張。");
    else if (c.innerH > 36) add("warn", "內高 " + c.innerH + " mm 偏高：打印時間與重心上升，確認確有疊放需求。");
    else add("ok", "內高 " + c.innerH + " mm：可容納主板 + 模塊疊放與走線。");
    add("warn", "懸垂/橋接：牆體垂直無懸垂；上蓋 OLED 窗跨度 28 mm、USB 開口跨度 12 mm 需橋接，" +
      "上蓋外表面朝下平放、橋接風扇拉滿，一般無需支撐。");
    if (c.L > 220 || c.W > 220) add("bad", "單件外形 " + encFmt(c.L) + " × " + encFmt(c.W) +
      " mm 超過常見 220 × 220 熱牀，需大尺寸打印機或分件。");
    else if (2 * c.L + 8 > 220) add("warn", "合併並排寬 " + encFmt(2 * c.L + 8) +
      " mm 超過 220 熱牀：合併文件請在切片軟件裏重新排版，或分開打印兩件。");
    else add("ok", "熱牀：單件與合併並排均可放進 220 × 220 熱牀。");
    add("ok", "模型實體體積約 " + encFmt(vol, 1) + " cm³（底殼+上蓋），為幾何粗估。");
    return out;
  }
  function initEnclosure(root, idea) {
    var box = root.querySelector("[data-enc]");
    if (!box || idea.id !== 1) return;
    var canvas = box.querySelector("[data-enc-canvas]"),
        statsEl = box.querySelector("[data-enc-stats]"),
        checksEl = box.querySelector("[data-enc-checks]");
    var az = -38, el = 30, cur = null, geo = null;
    function readParams() {
      var p = {tol: box.querySelector("[data-enc-tol]").value};
      box.querySelectorAll("[data-enc-num]").forEach(function (inp) {
        p[inp.dataset.encNum] = parseFloat(inp.value);
      });
      p.wall = Math.min(3.6, Math.max(1.2, p.wall || 2));
      p.gap = Math.min(2.5, Math.max(0.4, p.gap || 1));
      p.innerH = Math.min(40, Math.max(16, p.innerH || 24));
      p.boardL = Math.min(90, Math.max(40, p.boardL || 57.15));
      p.boardW = Math.min(45, Math.max(18, p.boardW || 27.94));
      p.explode = Math.min(34, Math.max(0, p.explode == null ? 18 : p.explode));
      return p;
    }
    function draw() {
      if (!cur || !canvas) return;
      var ctx = canvas.getContext("2d"), Wpx = canvas.width, Hpx = canvas.height;
      var cs = getComputedStyle(document.documentElement);
      var ink = cs.getPropertyValue("--ink").trim() || "#16211c";
      var muted = cs.getPropertyValue("--muted").trim() || "#52625a";
      ctx.clearRect(0, 0, Wpx, Hpx);
      var azr = az * Math.PI / 180, elr = el * Math.PI / 180;
      var cosA = Math.cos(azr), sinA = Math.sin(azr), cosE = Math.cos(elr), sinE = Math.sin(elr);
      var cz = (cur.H + cur.explode) / 2;
      function proj(pt) {
        var x = pt[0] - cur.L / 2, y = pt[1] - cur.W / 2, z = pt[2] - cz;
        var x1 = x * cosA - y * sinA, y1 = x * sinA + y * cosA;
        return {x: x1, y: -(z * cosE + y1 * sinE), depth: -y1 * cosE + z * sinE};
      }
      var tris = encTris(cur, geo, "preview").map(function (t) {
        var n = encNormal(t);
        var ny1 = n[0] * sinA + n[1] * cosA;
        var facing = -ny1 * cosE + n[2] * sinE;
        var pts = t.pts.map(proj);
        return {part: t.part, n: n, facing: facing, pts: pts,
          depth: (pts[0].depth + pts[1].depth + pts[2].depth) / 3};
      }).filter(function (t) { return t.facing > 0.02; });
      var minX = 1e9, maxX = -1e9, minY = 1e9, maxY = -1e9;
      tris.forEach(function (t) { t.pts.forEach(function (p) {
        minX = Math.min(minX, p.x); maxX = Math.max(maxX, p.x);
        minY = Math.min(minY, p.y); maxY = Math.max(maxY, p.y);
      }); });
      var scale = Math.min((Wpx - 150) / (maxX - minX), (Hpx - 130) / (maxY - minY));
      var ox = Wpx / 2 - (minX + maxX) / 2 * scale, oy = Hpx / 2 - (minY + maxY) / 2 * scale;
      function scr(p) { return [p.x * scale + ox, p.y * scale + oy]; }
      tris.sort(function (a, b) { return a.depth - b.depth; }); /* 畫家算法：遠先畫 */
      var light = [-0.35, -0.55, 0.76];
      tris.forEach(function (t) {
        var rgb = t.part === "lid" ? [217, 138, 31] : [11, 122, 110];
        var d = Math.max(0, t.n[0] * light[0] + t.n[1] * light[1] + t.n[2] * light[2]);
        var f = 0.52 + 0.55 * d;
        ctx.beginPath();
        t.pts.forEach(function (p, i) {
          var s = scr(p); if (i === 0) ctx.moveTo(s[0], s[1]); else ctx.lineTo(s[0], s[1]);
        });
        ctx.closePath();
        ctx.fillStyle = "rgb(" + rgb.map(function (v) {
          return Math.min(255, Math.round(v * f));
        }).join(",") + ")";
        ctx.fill();
        ctx.strokeStyle = ctx.fillStyle; ctx.lineWidth = 1; ctx.stroke(); /* 同色描邊消三角接縫 */
      });
      /* 尺寸標註：長 / 寬沿底邊、高沿豎邊，屏幕空間偏移 */
      ctx.font = "600 25px system-ui, sans-serif";
      function dim(a, b, off, label) {
        var pa = scr(proj(a)), pb = scr(proj(b));
        var dx = pb[0] - pa[0], dy = pb[1] - pa[1], len = Math.sqrt(dx * dx + dy * dy) || 1;
        var nx = -dy / len * off, ny = dx / len * off;
        ctx.strokeStyle = muted; ctx.fillStyle = ink; ctx.lineWidth = 1.4;
        ctx.beginPath();
        ctx.moveTo(pa[0] + nx, pa[1] + ny); ctx.lineTo(pb[0] + nx, pb[1] + ny);
        ctx.moveTo(pa[0], pa[1]); ctx.lineTo(pa[0] + nx * 1.25, pa[1] + ny * 1.25);
        ctx.moveTo(pb[0], pb[1]); ctx.lineTo(pb[0] + nx * 1.25, pb[1] + ny * 1.25);
        ctx.stroke();
        ctx.textAlign = "center";
        ctx.fillText(label, (pa[0] + pb[0]) / 2 + nx * 1.7, (pa[1] + pb[1]) / 2 + ny * 1.7 + 7);
      }
      dim([0, 0, 0], [cur.L, 0, 0], 30, "長 " + encFmt(cur.L));
      dim([cur.L, 0, 0], [cur.L, cur.W, 0], 30, "寬 " + encFmt(cur.W));
      dim([cur.L, 0, 0], [cur.L, 0, cur.H], 34, "高 " + encFmt(cur.H) + "（合蓋）");
    }
    function update() {
      cur = encCompute(readParams());
      geo = encGeometry(cur);
      var volBase = encVolume(geo.base), volLid = encVolume(geo.lid), vol = volBase + volLid;
      var effVol = vol * 0.85, mass = effVol * 1.24;
      var filamentM = effVol / (Math.PI * 0.0875 * 0.0875) / 100;
      var hours = effVol / 9 + 0.3;
      function stat(label, value, sub) {
        return '<div class="enc-stat"><span>' + label + "</span><b>" + value + "</b><small>" +
          sub + "</small></div>";
      }
      statsEl.innerHTML =
        stat("外形尺寸（合蓋）", encFmt(cur.L) + " × " + encFmt(cur.W) + " × " + encFmt(cur.H) + " mm",
          "長 × 寬 × 高") +
        stat("內腔", encFmt(cur.L - 2 * cur.wall) + " × " + encFmt(cur.W - 2 * cur.wall) +
          " × " + encFmt(cur.innerH, 0) + " mm", "板 " + encFmt(cur.boardL, 2) + " × " +
          encFmt(cur.boardW, 2) + "，有效間隙 " + encFmt(cur.gapEff, 2) + " mm") +
        stat("耗材估算（PLA）", "約 " + encFmt(mass, 0) + " g · " + encFmt(filamentM, 1) + " m",
          "底殼 " + encFmt(volBase, 1) + " + 上蓋 " + encFmt(volLid, 1) + " cm³ 實體，85% 有效體積粗估") +
        stat("打印時長粗估", "約 " + encFmt(hours, 1) + " 小時", "按約 9 cm³/h 擠出速度，含預熱粗估");
      checksEl.innerHTML = encChecks(cur, vol).map(function (ch) {
        return '<li class="' + (ch.level === "ok" ? "" : ch.level) + '">' +
          (ch.level === "ok" ? "✓ " : ch.level === "bad" ? "✕ " : "⚠ ") + esc(ch.text) + "</li>";
      }).join("");
      draw();
    }
    box.querySelectorAll("[data-enc-range]").forEach(function (range) {
      range.addEventListener("input", function () {
        var num = box.querySelector('[data-enc-num="' + range.dataset.encRange + '"]');
        if (num) num.value = range.value;
        update();
      });
    });
    box.querySelectorAll("[data-enc-num]").forEach(function (num) {
      num.addEventListener("input", function () {
        var range = box.querySelector('[data-enc-range="' + num.dataset.encNum + '"]');
        if (range && num.value !== "") range.value = num.value;
        update();
      });
    });
    box.querySelector("[data-enc-tol]").addEventListener("change", update);
    box.querySelector("[data-enc-reset]").addEventListener("click", function () {
      az = -38; el = 30; draw();
    });
    var drag = null;
    canvas.addEventListener("pointerdown", function (e) {
      drag = {x: e.clientX, y: e.clientY};
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener("pointermove", function (e) {
      if (!drag) return;
      az += (e.clientX - drag.x) * 0.45;
      el = Math.min(78, Math.max(-12, el + (e.clientY - drag.y) * 0.35));
      drag = {x: e.clientX, y: e.clientY};
      draw();
    });
    ["pointerup", "pointercancel"].forEach(function (ev) {
      canvas.addEventListener(ev, function () { drag = null; });
    });
    box.querySelectorAll("[data-enc-dl]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        if (!cur || !geo) update();
        var tag = "L" + encFmt(cur.L) + "xW" + encFmt(cur.W) + "xH" + encFmt(cur.H) +
          "_wall" + encFmt(cur.wall) + "_gap" + encFmt(cur.gap) +
          "_inner" + encFmt(cur.innerH, 0) + "_" + cur.tol;
        var kind = btn.dataset.encDl;
        if (kind === "base-stl")
          encDownload(encStlBlob(encTris(cur, geo, "base")), "enclosure_base_" + tag + ".stl");
        else if (kind === "lid-stl")
          encDownload(encStlBlob(encTris(cur, geo, "lid")), "enclosure_lid_" + tag + ".stl");
        else if (kind === "both-stl")
          encDownload(encStlBlob(encTris(cur, geo, "both")), "enclosure_both_" + tag + ".stl");
        else encDownload(enc3mfBlob(cur, geo), "enclosure_" + tag + ".3mf");
      });
    });
    update();
  }
  function renderIdea(idea) {
    var rec = simRecords.filter(function (r) { return r.ideaId === idea.id; })[0] || null;
    var sts = stageStates(idea), t = bomTotals(idea.bom), cost = costScore(idea.bom);
    dTitle.textContent = idea.title;
    dPitch.textContent = idea.pitch || "";
    dChips.innerHTML =
      '<span class="tag cat">' + esc(idea.platform) + '</span><span class="tag cat">' + esc(idea.aiCapability) +
      '</span><span class="tag cat">' + esc(idea.scene) + '</span><span class="tag">' +
      esc(STATUS_LABEL[idea.status] || idea.status) + " · 綜合 " + composite(idea) + '</span><span class="tag">難度 ' +
      "★".repeat(idea.difficulty) + "☆".repeat(5 - idea.difficulty) + "</span>" +
      '<span class="drawer-total">' + (t.priced ? range(t.low, t.high) : "價格待核實") +
      (t.unpriced ? " +" + t.unpriced + "項待核實" : "") + "</span>";
    dNav.innerHTML = STAGE_NAMES.map(function (n, i) {
      return '<button type="button" data-dsec="' + STAGE_KEYS[i] + '" class="' +
        (sts[i].state === "current" ? "cur" : sts[i].state === "done" ? "done" : "") + '">' +
        (sts[i].state === "done" ? "✓ " : (i + 1) + " ") + n + "</button>";
    }).join("");
    var creative =
      '<div class="scores">' + scoreBar("可行", idea.feasibility) + scoreBar("趣味", idea.fun) +
      scoreBar("實用", idea.usefulness) + scoreBar("成本", cost) + "</div>" +
      "<h4>硬件方案</h4><p class=\"pre\">" + esc(idea.hardware) + "</p>" +
      "<h4>AI 路線</h4><p class=\"pre\">" + esc(idea.aiApproach) + "</p>" +
      "<h4>MVP 步驟</h4><p class=\"pre\">" + esc(idea.mvpSteps) + "</p>" +
      (idea.tags ? '<p class="muted">標籤：' + esc(idea.tags) + "</p>" : "");
    var procure =
      (idea.simStatus !== "sim_passed"
        ? '<p class="lock-note">🔒 採購閘門：仿真未通過，不進採購清單。以下 BOM 為預算草案，先算賬、後下單。</p>' : "") +
      bomTable(idea.bom) +
      '<p class="muted">採購狀態：' + esc(PROCURE_LABEL[idea.procureStatus] || idea.procureStatus) +
      (idea.procureNote ? "。" + esc(idea.procureNote) : "") + "</p>";
    var steps = idea.assemblySteps || [];
    var assembly = steps.length
      ? '<ol class="asm-steps">' + steps.map(function (st) {
          return "<li><b>" + esc(st.title) + "</b><br>" + esc(st.detail) +
            (st.image ? '<span class="img-note">🖼 配圖：' + esc(st.image) + "</span>" : "") +
            (st.solder ? '<span class="solder">🔥 焊接：' + esc(st.solder) + "</span>" : "") + "</li>";
        }).join("") + "</ol>"
      : '<p class="muted">組裝指導待備：採購到貨後按實物補步驟與配圖（含焊接注意）。</p>';
    if (rec && (rec.wiringImage || (rec.artifacts && rec.artifacts.wiring)))
      assembly += '<p class="muted">接線圖見上方「仿真驗證」段，裝配時對照針腳逐項核對。</p>';
    if (idea.solderNotes)
      assembly += "<h4>焊接注意</h4><p class=\"pre\">" + esc(idea.solderNotes) + "</p>";
    assembly += enclosureHtml(idea);
    var finished = idea.finishedAt || idea.finishedNote
      ? '<p class="pre">' + esc([idea.finishedAt ? "驗收：" + idea.finishedAt : "", idea.finishedNote]
          .filter(Boolean).join("\n")) + "</p>"
      : '<p class="muted">暫無成品記錄。組裝完成後點亮驗收，記錄實物指標（音質、功耗、穩定性等仿真驗不了的項）。</p>';
    var risks = "<h4>風險 / 備註</h4><p class=\"pre\">" + esc(idea.risks || "—") + "</p>" +
      (idea.simNote && rec ? "" : idea.simNote ? '<p class="muted">仿真備註：' + esc(idea.simNote) + "</p>" : "");
    dBody.innerHTML =
      sectionHtml(0, sts[0], creative) +
      sectionHtml(1, sts[1], simContent(idea, rec)) +
      sectionHtml(2, sts[2], procure) +
      sectionHtml(3, sts[3], assembly) +
      sectionHtml(4, sts[4], finished + risks);
    initBoardViewer(dBody, idea);
    initEnclosure(dBody, idea);
    dBody.scrollTop = 0;
  }
  function renderExample(ex) {
    var t = bomTotals(ex.bom);
    var st = simStatuses.filter(function (x) { return ex.title.indexOf(x.match) !== -1; })[0];
    dTitle.textContent = ex.title;
    dPitch.textContent = ex.pitch || "";
    dChips.innerHTML = '<span class="tag cat">' + esc(ex.platform) + '</span><span class="tag cat">' +
      esc(ex.aiCapability) + '</span><span class="tag cat">' + esc(ex.scene || "") + "</span>" +
      '<span class="drawer-total">' + (t.priced ? range(t.low, t.high) : "價格待核實") + "</span>";
    dNav.innerHTML = '<button type="button" data-dsec="procure" class="cur">3 採購</button>';
    dBody.innerHTML =
      '<section class="dsec current" id="dsec-procure"><div class="dsec-head">' +
      '<span class="dsec-num">3</span><h3>採購 · 整機 BOM</h3>' +
      '<span class="state-chip current">' + (st ? "仿真：" + esc(st.status) : "整機示例") + "</span></div>" +
      '<p class="dsec-out">產物：' + STAGE_OUTPUT[2] + "</p>" + bomTable(ex.bom) +
      '<p class="muted">該整機示例未映射到創意庫點子；仿真未通過前不進採購清單。</p></section>';
    dBody.scrollTop = 0;
  }


  /* ---------- 外部項目詳情：先進內部抽屜（BOM 拆解 + 3D 拆解），原項目鏈接在詳情內 ---------- */
  var externalProjects = CFG.external || [];
  function extBom(x) {
    var bySlug = {};
    parts.forEach(function (p) { bySlug[p.slug] = p; });
    return (x.parts || []).map(function (slug) {
      var p = bySlug[slug];
      if (!p) return {name: slug, qty: 1, priceLow: null, priceHigh: null,
                      note: "價格冊未匹配，價格待核實"};
      return {name: p.name, slug: slug, qty: 1, priceLow: p.priceLow, priceHigh: p.priceHigh,
              sourceLabel: p.sourceLabel, checkedAt: p.checkedAt, sourceUrl: p.sourceUrl};
    });
  }
  function extViewerHtml(x, bom) {
    var models = CFG.models || {};
    var items = bom.filter(function (r) { return r.slug && models[r.slug]; });
    if (!items.length) return '<p class="muted">核心零件 3D 模型待補。</p>';
    var first = items[0], m = models[first.slug];
    return '<h4>3D 拆解 · 核心零件（點零件切換模型）</h4><div class="bv" data-ext-bv>' +
      '<div class="bv-head"><b data-ext3d-title>' + esc(first.name) + '</b>' +
      '<span class="bv-tag">真 GLB 模型 · 拖動旋轉 · 雙指縮放</span></div>' +
      '<div class="bv-stage"><model-viewer class="bv-mv" data-ext-mv src="' + esc(modelUrl(m.file)) +
      '" alt="' + esc(first.name) + ' 3D 重建模型" camera-controls touch-action="pan-y" ' +
      'camera-orbit="-35deg 62deg auto" shadow-intensity="0.7" environment-image="neutral" ' +
      'loading="lazy" reveal="auto"><div class="bv-loading" slot="poster">正在加載 3D 模型…</div></model-viewer></div>' +
      '<div class="ext3d-chips">' + items.map(function (r, i) {
        return '<button type="button" data-ext3d="' + esc(r.slug) + '" data-ext3d-name="' + esc(r.name) +
          '" class="' + (i === 0 ? "sel" : "") + '">' + (i + 1) + " " + esc(r.name) + "</button>";
      }).join("") + "</div>" +
      '<p class="muted" data-ext3d-meta></p>' +
      '<div class="bv-note">3D 重建示意、非官方渲染，複用價格冊器件模型（66 件文檔 3D）；整機拼裝以原項目文檔與接線為準。</div></div>';
  }
  function initExtViewer(root, x, bom) {
    var box = root.querySelector("[data-ext-bv]"); if (!box) return;
    var mv = box.querySelector("[data-ext-mv]"), title = box.querySelector("[data-ext3d-title]"),
        meta = box.querySelector("[data-ext3d-meta]"), models = CFG.models || {};
    var bySlug = {}; bom.forEach(function (r) { bySlug[r.slug] = r; });
    function show(slug, name) {
      var m = models[slug], r = bySlug[slug]; if (!m || !mv) return;
      mv.src = modelUrl(m.file); mv.alt = name + " 3D 重建模型";
      title.textContent = name;
      meta.textContent = "價格冊：" + range(r.priceLow, r.priceHigh) +
        (m.dimsMm ? " · 尺寸約 " + m.dimsMm.join("×") + "mm" : "") +
        " · 模型 " + Math.round((m.bytes || 0) / 1024) + " KB · " + (m.source || "重建示意");
      box.querySelectorAll("[data-ext3d]").forEach(function (b) {
        b.classList.toggle("sel", b.dataset.ext3d === slug);
      });
      root.querySelectorAll(".bom-table tbody tr.bom-row").forEach(function (tr) {
        tr.classList.toggle("bv-row-hot", tr.textContent.indexOf(name) !== -1);
      });
    }
    loadModelViewer(function (ok) {
      if (!ok && mv) mv.outerHTML = '<div class="bv-loading">3D 組件加載失敗（網絡），可看下方 BOM 拆解表。</div>';
    });
    box.querySelectorAll("[data-ext3d]").forEach(function (b) {
      b.addEventListener("click", function () { show(b.dataset.ext3d, b.dataset.ext3dName); });
    });
    var first = box.querySelector("[data-ext3d]");
    if (first) show(first.dataset.ext3d, first.dataset.ext3dName);
  }
  function renderExternal(x) {
    var bom = extBom(x), t = bomTotals(bom);
    var licBad = /noncommercial|非商用|CC BY-NC/i.test(x.license || "");
    dTitle.textContent = x.name;
    dPitch.textContent = x.note || "";
    dChips.innerHTML = '<span class="tag cat">' + esc(x.category) + '</span>' +
      '<span class="tag' + (licBad ? " lic-bad" : "") + '">' + esc(x.license) + "</span>" +
      '<span class="tag">難度 ' + "★".repeat(x.difficulty) + "☆".repeat(5 - x.difficulty) + "</span>" +
      '<span class="drawer-total">' + (t.priced ? range(t.low, t.high) : "價格待核實") +
      (t.unpriced ? " +" + t.unpriced + "項待核實" : "") + "</span>";
    var sts = [
      {state: "done", chip: "✓ 已收錄", next: ""},
      {state: "current", chip: "當前關卡 · 仿真未驗證", next: "照原項目方案在工作台建 iterx 項目跑仿真；未通過前不進採購。"},
      {state: "locked", chip: "🔒 待解鎖 · 未仿真通過不進採購", next: "解鎖條件：仿真段通過。下方 BOM 先作預算草案算賬。"},
      {state: "locked", chip: "🔒 待解鎖 · 組裝指導見原項目文檔", next: "採購到貨後按原項目文檔裝配，焊接注意見原項目説明。"},
      {state: "locked", chip: "未開始", next: "組裝完成後點亮驗收，記錄實物指標。"}];
    dNav.innerHTML = STAGE_NAMES.map(function (n, i) {
      return '<button type="button" data-dsec="' + STAGE_KEYS[i] + '" class="' +
        (sts[i].state === "current" ? "cur" : sts[i].state === "done" ? "done" : "") + '">' +
        (sts[i].state === "done" ? "✓ " : (i + 1) + " ") + n + "</button>";
    }).join("");
    var srcBtn = '<p style="margin:14px 0 0"><a class="ext-src-btn" href="' + esc(x.url) +
      '" target="_blank" rel="noopener">查看原項目 ↗</a></p>' +
      '<p class="muted">來源：外部開源項目索引，介紹/許可證以原項目為準' +
      (licBad ? "；該項目標註非商用，只能自用/學習，商用須自研替代或另行授權" : "") + "。</p>";
    var creative = "<h4>項目介紹</h4><p class=\"pre\">" + esc(x.note || "—") + "</p>" +
      '<p class="muted">分類：' + esc(x.category) + " · 許可證：" + esc(x.license) +
      " · 難度 " + x.difficulty + "/5<br>原項目預算口徑：" + esc(x.budget || "—") + "</p>" + srcBtn;
    var sim = '<p style="margin:12px 0 0"><span class="sim-badge">仿真未驗證</span></p>' +
      extViewerHtml(x, bom) +
      '<p class="muted">先看核心零件 3D 拆解核對形態與尺寸，再決定是否照原項目方案跑仿真驗證接線與固件。</p>';
    var procure = '<p class="lock-note">🔒 採購閘門：仿真未通過，不進採購清單。以下為按價格冊實價拆的 BOM 預估單，先算賬、後下單。</p>' +
      bomTable(bom);
    var assembly = '<p class="muted">組裝步驟、接線圖與焊接注意以原項目文檔為準；採購到貨後對照 BOM 逐項裝配。</p>' + srcBtn;
    var finished = '<p class="muted">暫無成品記錄。照原項目做完後點亮驗收，記錄實物指標。</p>' + srcBtn;
    dBody.innerHTML =
      sectionHtml(0, sts[0], creative) + sectionHtml(1, sts[1], sim) +
      sectionHtml(2, sts[2], procure) + sectionHtml(3, sts[3], assembly) +
      sectionHtml(4, sts[4], finished);
    initExtViewer(dBody, x, bom);
    dBody.scrollTop = 0;
  }
  function openExternal(idx, fromEl) {
    var x = externalProjects[idx]; if (!x) return false;
    currentIdeaId = null;
    openDrawer(function () { renderExternal(x); }, "#ext-" + idx, fromEl);
    return true;
  }

  function openDrawer(render, hash, fromEl) {
    if (!isOpen) {
      opener = fromEl || document.activeElement;
      prevHash = location.hash && location.hash !== hash ? location.hash : "";
      savedScrollY = window.scrollY;
      document.body.style.overflow = "hidden";
      var sbw = window.innerWidth - document.documentElement.clientWidth;
      if (sbw > 0) document.body.style.paddingRight = sbw + "px";
    }
    render();
    drawer.hidden = false;
    requestAnimationFrame(function () {
      overlay.classList.add("open"); drawer.classList.add("open");
    });
    isOpen = true;
    if (hash && location.hash !== hash)
      setHash(hash);
    dClose.focus();
  }
  function closeDrawer(opts) {
    opts = opts || {};
    if (!isOpen) return;
    isOpen = false; currentIdeaId = null;
    overlay.classList.remove("open"); drawer.classList.remove("open");
    setTimeout(function () { if (!isOpen) drawer.hidden = true; }, 280);
    document.body.style.overflow = ""; document.body.style.paddingRight = "";
    if (!opts.keepHash)
      setHash(prevHash);
    if (!opts.skipFocus && opener && document.contains(opener)) opener.focus();
    if (Math.abs(window.scrollY - savedScrollY) > 1 && !opts.skipScroll)
      window.scrollTo(0, savedScrollY);
    opener = null;
  }
  function openIdea(id, fromEl) {
    var idea = ideas.filter(function (i) { return i.id === id; })[0];
    if (!idea) return false;
    currentIdeaId = id;
    openDrawer(function () { renderIdea(idea); }, "#idea-" + id, fromEl);
    return true;
  }
  function openExample(idx, fromEl) {
    var ex = examples[idx]; if (!ex) return;
    var idea = ideas.filter(function (i) { return i.title === ex.title; })[0];
    if (idea) { openIdea(idea.id, fromEl); return; }
    currentIdeaId = null;
    openDrawer(function () { renderExample(ex); }, "", fromEl);
  }
  dClose.addEventListener("click", function () { closeDrawer(); });
  overlay.addEventListener("click", function () { closeDrawer(); });
  dNav.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-dsec]"); if (!btn) return;
    var sec = $("dsec-" + btn.dataset.dsec);
    if (sec) dBody.scrollTo({top: sec.offsetTop - 12, behavior: "smooth"});
  });
  dBody.addEventListener("click", function (e) {
    var lb = e.target.closest("[data-lightbox]");
    if (lb) { openLightbox(lb.dataset.lightbox); return; }
    var pl = e.target.closest("[data-part-search]");
    if (pl) jumpToPart(pl.dataset.partSearch);
  });
  function jumpToPart(name) {
    closeDrawer({skipFocus: true, skipScroll: true, keepHash: true});
    var q = $("q");
    if (q) { q.value = name; q.dispatchEvent(new Event("input", {bubbles: true})); }
    setHash("#parts-sec");
    var target = $("parts-sec-title") || $("parts-sec");
    if (target) target.scrollIntoView({behavior: "smooth"});
  }
  /* lightbox */
  var lbImg = lightbox.querySelector("img"), lbReturnFocus = null;
  function openLightbox(src) {
    lbImg.src = src; lbReturnFocus = document.activeElement;
    lightbox.classList.add("open");
    lightbox.querySelector(".lightbox-close").focus();
  }
  function closeLightbox() {
    lightbox.classList.remove("open"); lbImg.removeAttribute("src");
    if (lbReturnFocus && document.contains(lbReturnFocus)) lbReturnFocus.focus();
  }
  lightbox.addEventListener("click", closeLightbox);
  /* 鍵盤：Esc / 焦點陷阱 */
  document.addEventListener("keydown", function (e) {
    if (lightbox.classList.contains("open")) {
      if (e.key === "Escape") { e.preventDefault(); closeLightbox(); }
      return;
    }
    if (!isOpen) return;
    if (e.key === "Escape") { e.preventDefault(); closeDrawer(); return; }
    if (e.key === "Tab") {
      var focusables = drawer.querySelectorAll(
        'button, a[href], input, select, textarea, [tabindex]:not([tabindex="-1"])');
      var list = Array.prototype.filter.call(focusables, function (el) {
        return !el.disabled && el.offsetParent !== null; });
      if (!list.length) return;
      var first = list[0], last = list[list.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---------- 卡片 / 鏈接激活 ---------- */
  document.addEventListener("click", function (e) {
    var plink = e.target.closest("[data-part-search]");
    if (plink && !drawer.contains(plink)) { jumpToPart(plink.dataset.partSearch); return; }
    var link = e.target.closest('a[href^="#idea-"]');
    if (link) {
      var id = parseInt(link.getAttribute("href").slice(6), 10);
      if (openIdea(id, link)) { e.preventDefault(); return; }
    }
    var card = e.target.closest("[data-open-idea],[data-open-example],[data-open-external]");
    if (!card || drawer.contains(e.target)) return;
    if (e.target.closest("a,button,input,select,textarea,label,summary")) return;
    if (card.dataset.openIdea) openIdea(parseInt(card.dataset.openIdea, 10), card);
    else if (card.dataset.openExternal != null) openExternal(parseInt(card.dataset.openExternal, 10), card);
    else openExample(parseInt(card.dataset.openExample, 10), card);
  });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var card = e.target.closest ? e.target.closest("[data-open-idea],[data-open-example],[data-open-external]") : null;
    if (!card || e.target !== card) return;
    e.preventDefault();
    if (card.dataset.openIdea) openIdea(parseInt(card.dataset.openIdea, 10), card);
    else if (card.dataset.openExternal != null) openExternal(parseInt(card.dataset.openExternal, 10), card);
    else openExample(parseInt(card.dataset.openExample, 10), card);
  });
  window.addEventListener("hashchange", function () {
    var m = location.hash.match(/^#idea-(\d+)$/);
    var mx = location.hash.match(/^#ext-(\d+)$/);
    if (m) { if (parseInt(m[1], 10) !== currentIdeaId) openIdea(parseInt(m[1], 10), null); }
    else if (mx) { if (!isOpen) openExternal(parseInt(mx[1], 10), null); }
    else if (isOpen) closeDrawer({keepHash: true});
  });
  var mx0 = location.hash.match(/^#ext-(\d+)$/);
  if (mx0) openExternal(parseInt(mx0[1], 10), null);
  window.OHB_BRIDGE = Object.assign(window.OHB_BRIDGE || {}, {
    openIdea: openIdea,
    openExample: openExample,
    openExternal: openExternal
  });

  /* ---------- 卡片下一步行 + 段位篩選 ---------- */
  ideas.forEach(function (idea) {
    var card = $("idea-" + idea.id); if (!card) return;
    card.dataset.bucket = bucketOf(idea);
    var nxt = card.querySelector("[data-next-text]");
    if (nxt) nxt.innerHTML = "<b>下一步：</b>" + esc(nextAction(idea));
  });
  var filterBox = $("ideaFilters");
  if (filterBox) {
    var counts = {all: ideas.length};
    ideas.forEach(function (i) { counts[bucketOf(i)] = (counts[bucketOf(i)] || 0) + 1; });
    filterBox.innerHTML = BUCKETS.map(function (b) {
      return '<button type="button" class="chip" data-bucket="' + b[0] + '" aria-pressed="' +
        (b[0] === "all") + '">' + b[1] + '<span class="n">' + (counts[b[0]] || 0) + "</span></button>";
    }).join("");
    filterBox.addEventListener("click", function (e) {
      var btn = e.target.closest("[data-bucket]"); if (!btn) return;
      filterBox.querySelectorAll(".chip").forEach(function (c) {
        c.setAttribute("aria-pressed", String(c === btn)); });
      var want = btn.dataset.bucket, shown = 0;
      ideas.forEach(function (idea) {
        var card = $("idea-" + idea.id); if (!card) return;
        var ok = want === "all" || card.dataset.bucket === want;
        card.style.display = ok ? "" : "none";
        if (ok) shown++;
      });
      var empty = $("ideaFilterEmpty");
      if (empty) {
        empty.hidden = shown > 0;
        if (!shown) empty.textContent = "這一段暫時沒有點子——流程卡在前一段，先推進當前關卡。";
      }
    });
  }

  /* ---------- 流程條：計數 + 滾動高亮 + 高度同步 ---------- */
  var flowbar = document.querySelector(".flowbar");
  if (flowbar) {
    var stageCounts = [
      ideas.length,
      ideas.filter(function (i) { return i.simStatus === "sim_passed"; }).length + "/" + ideas.length,
      ideas.filter(function (i) { return bucketOf(i) === "procure"; }).length,
      ideas.filter(function (i) { return bucketOf(i) === "assembly"; }).length,
      ideas.filter(function (i) { return bucketOf(i) === "finished"; }).length
    ];
    flowbar.querySelectorAll(".flow-step").forEach(function (el, i) {
      var c = el.querySelector(".fcount");
      if (c) c.textContent = stageCounts[i];
      el.addEventListener("click", function () { setActiveStage(i); });
    });
    var setActiveStage = function (idx) {
      flowbar.querySelectorAll(".flow-step").forEach(function (el, i) {
        el.classList.toggle("active", i === idx);
        if (i === idx) el.setAttribute("aria-current", "true");
        else el.removeAttribute("aria-current");
      });
    };
    setActiveStage(0);
    var sectionStage = {"spark-sec":0,"ideas-sec":0,"sim-sec":1,"parts-sec-title":2,
                        "examples-sec":2,"external-sec":2,"asm-sec":3,"finished-sec":4};
    if (window.IntersectionObserver) {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (en.isIntersecting && en.target.id in sectionStage)
            setActiveStage(sectionStage[en.target.id]);
        });
      }, {rootMargin: "-25% 0px -65% 0px"});
      Object.keys(sectionStage).forEach(function (id) {
        var el = $(id); if (el) io.observe(el);
      });
    }
    var syncFlowH = function () {
      document.documentElement.style.setProperty("--flowbar-h", flowbar.offsetHeight + "px");
    };
    syncFlowH();
    window.addEventListener("resize", syncFlowH);
    if (window.ResizeObserver) new ResizeObserver(syncFlowH).observe(flowbar);
  }

  /* ---------- 成品記錄區 ---------- */
  var finishedBox = $("finishedList");
  if (finishedBox) {
    var done = ideas.filter(function (i) { return i.finishedAt || i.finishedNote; });
    finishedBox.innerHTML = done.length
      ? done.map(function (i) {
          return '<div class="finished-empty"><b>' + esc(i.title) + "</b> · 驗收 " +
            esc(i.finishedAt || "") + "<br>" + esc(i.finishedNote || "") + "</div>";
        }).join("")
      : '<div class="finished-empty">暫無成品（0/' + ideas.length + "）。五段走完的點子在這裏記錄驗收結果——" +
        "當前瓶頸在仿真段：" + ideas.filter(function (i) { return i.simStatus === "sim_passed"; }).length +
        "/" + ideas.length + " 已通過，先把仿真關卡推進。</div>";
  }

  /* ---------- 需求拆解：描述想法 → 平台/零件/步驟 ----------
     規則數據來自 data/decompose-rules.json（生成時內嵌），引擎不寫死場景映射；
     本地規則拆解，不調用模型、不保存輸入；工作台版為 AI 拆解（Skill: hardware-idea-decompose）。 */
  var GEN_DATA = CFG.decomposeRules || {};
  var GEN_RULES = GEN_DATA.rules || [];
  var GEN_CONSTRAINTS = GEN_DATA.constraints || [
    {keywords:["户外","陽台","室外","防水"], label:"户外使用", note:"加防水外殼與防潮處理，供電優先電池/太陽能"},
    {keywords:["離線","不用網","沒網","斷網"], label:"離線優先", note:"核心功能本地完成，雲端只做增強"},
    {keywords:["便宜","低成本","省錢","預算"], label:"成本優先", note:"先按 BOM 合計算賬，待核實項核價後再下單"},
    {keywords:["小巧","便攜","迷你"], label:"小體積", note:"優先小板方案，電池容量與續航先定目標"},
    {keywords:["續航","太陽能","低功耗"], label:"長續航", note:"深度睡眠+間歇採樣，電池/太陽能供電"},
    {keywords:["提醒","推送","通知","報警"], label:"主動提醒", note:"閾值/事件觸發推送，本地聲光提醒兜底"}
  ];
  function genNormalize(r) {
    if (!r) return null;
    var plat = r.platform || {};
    var score = r.scoreSuggestion || r.scores || {};
    var steps = Array.isArray(r.steps) ? r.steps.map(function (s) {
        return {stage: s.stage, title: s.title || "", detail: s.detail || "", gate: s.gate || ""};
      }) : [
        {stage:"創意", title:"立項與拆解", detail:"確認功能清單、預算與 MVP 邊界。", gate:""},
        {stage:"仿真", title:"iterx check/build/sim", detail:(r.steps || {}).sim || "驗接線與核心鏈路。", gate:"仿真通過才進採購"},
        {stage:"採購", title:"採購閘門", detail:"按 BOM 核價下單，待核實項先核價。", gate:"未仿真通過不下單"},
        {stage:"組裝", title:"組裝焊接", detail:"麵包板先行復現接線，再焊接/裝殼。", gate:"先測通斷/極性再上電"},
        {stage:"成品", title:"成品驗收", detail:(r.steps || {}).finished || "核心功能達預期。", gate:"記錄實測數據"}
      ];
    return {
      title: r.titleTemplate || r.title || "未命名點子",
      pitch: r.pitchTemplate || r.pitch || "",
      scene: r.scene || "", aiCapability: r.aiCapability || "",
      platformName: plat.recommended || plat.name || "",
      board: plat.recommendedBoard || "",
      platformReason: plat.reason || "",
      alternatives: (plat.alternatives || []).map(function (a) {
        return {name: a.board || a.name || a.platform || "", tradeoff: a.tradeoff || ""};
      }),
      tradeoffs: plat.tradeoffs || "",
      functions: r.functions || null,
      hardware: r.hardware || "", aiApproach: r.aiApproach || "",
      mvpSteps: r.mvpSteps || "",
      parts: r.parts || [], steps: steps, risks: r.risks || [],
      difficulty: score.difficulty || r.difficulty || 3,
      scores: {feasibility: score.feasibility || 3, fun: score.fun || 3, usefulness: score.usefulness || 3},
      priority: typeof r.priority === "number" ? r.priority : 0,
      tags: r.tags || ""
    };
  }
  var GEN_FALLBACK = genNormalize(GEN_DATA.fallback) || genNormalize({
    titleTemplate:"通用 AI 硬件原型", pitchTemplate:"先用通用主控把感知—聯網—反饋鏈路跑通，再按場景換傳感器。",
    scene:"桌面", aiCapability:"大模型對話",
    platform:{recommended:"ESP32", recommendedBoard:"ESP32-S3 開發板",
      reason:"生態最全、零件最便宜、仿真與開源固件支持最好，適合先驗證想法。",
      alternatives:[{platform:"Seeed XIAO", board:"Seeed XIAO ESP32S3 Sense", tradeoff:"小體積自帶麥克風攝像頭，價格高一截"},
                    {platform:"樹莓派", board:"樹莓派 Raspberry Pi 5", tradeoff:"本地算力強，成本功耗高"}]},
    hardware:"ESP32-S3 + OLED + 杜邦線", aiApproach:"感知輸入→WiFi 聯網→雲端 AI→屏幕/聲音反饋",
    parts:[{name:"ESP32-S3 开发板",qty:1,role:"主控",kind:"core"},{name:"0.96寸 OLED 显示屏",qty:1,role:"反饋顯示",kind:"core"},
           {name:"杜邦线",qty:1,role:"接線輔料",kind:"aux"}],
    risks:["需求還不夠具體：補充場景詞（認鳥/語音/温濕度/攝像頭…）可得到更準的拆解"],
    scoreSuggestion:{difficulty:2,feasibility:4,fun:3,usefulness:3}, tags:"通用原型"
  });
  function genAnalyze(text) {
    var input = toSimp(String(text || "").trim()), lower = input.toLowerCase();
    var scored = GEN_RULES.map(function (r) {
      var hits = (r.keywords || []).filter(function (k) { return lower.indexOf(toSimp(String(k)).toLowerCase()) !== -1; });
      return {rule: genNormalize(r), hits: hits,
              priority: typeof r.priority === "number" ? r.priority : 0,
              score: hits.reduce(function (a, k) { return a + String(k).length; }, 0) + hits.length};
    }).filter(function (x) { return x.score > 0; })
      /* 複合場景裁決：同分按 priority 降序（數值越大越優先，如 access-security=100），無字段默認 0；
         次名仍作組合需求保留（如手勢門禁同分時 access-security 為主、vision-recognition 為組合）。 */
      .sort(function (a, b) { return b.score - a.score || b.priority - a.priority; });
    var primary = scored.length ? scored[0].rule : GEN_FALLBACK;
    var secondary = scored.slice(1).filter(function (x) { return x.score >= 3; }).slice(0, 2);
    var constraints = GEN_CONSTRAINTS.filter(function (c) {
      return (c.keywords || []).some(function (k) { return input.indexOf(toSimp(k)) !== -1; }); });
    var partMap = {}, partList = [];
    function addPart(x, extraRole) {
      if (partMap[x.name]) return;
      partMap[x.name] = true;
      var p = partByName[x.name] || matchPart(x.name);
      var isOpt = !!x.optional || x.kind === "optional";
      partList.push({name: x.name, qty: x.qty || 1, optional: isOpt,
        kind: x.kind || (isOpt ? "optional" : ""), role: x.role || "",
        priceLow: x.priceLow != null ? x.priceLow : (p ? p.priceLow : null),
        priceHigh: x.priceHigh != null ? x.priceHigh : (p ? p.priceHigh : null),
        sourceUrl: x.sourceUrl || (p ? p.sourceUrl : ""),
        sourceLabel: x.sourceLabel || (p ? (p.sourceLabel || "") : ""),
        checkedAt: x.checkedAt || (p ? (p.checkedAt || "") : ""),
        note: (x.role || "") + (extraRole || "") +
          (isOpt && !/可選|可选/.test(String(x.role || "")) ? "（可選）" : "")});
    }
    primary.parts.forEach(function (x) { addPart(x, ""); });
    secondary.forEach(function (x) {
      x.rule.parts.filter(function (p) { return !p.optional && p.kind !== "optional"; }).slice(0, 2)
        .forEach(function (p) { addPart(p, "（組合需求）"); });
    });
    constraints.forEach(function (c) { if (c.addPart) addPart(c.addPart, ""); });
    var funcs = primary.functions ? primary.functions.slice() : [
      primary.pitch,
      primary.hardware ? "硬件構成：" + primary.hardware : "",
      primary.aiApproach ? "AI 路線：" + primary.aiApproach : ""
    ].filter(Boolean);
    secondary.forEach(function (x) { funcs.push("組合需求：" + x.rule.title + "——" + x.rule.pitch); });
    return {input: input, primary: primary, secondary: secondary, constraints: constraints,
            hits: scored.length ? scored[0].hits : [], funcs: funcs.slice(0, 7),
            bom: partList.slice(0, 10)};
  }
  function genRender(result) {
    var r = result.primary, t = bomTotals(result.bom);
    var matchLine = result.hits.length
      ? "識別關鍵詞：" + result.hits.map(esc).join("、") +
        (result.secondary.length ? "；組合需求：" + result.secondary.map(function (x) { return esc(x.rule.title); }).join("、") : "") +
        (result.constraints.length ? "；約束：" + result.constraints.map(function (c) { return esc(c.label); }).join("、") : "")
      : "未命中場景詞，已按通用拆解骨架給出——補充場景詞（認鳥/語音/温濕度/攝像頭/植物/燈光…）可得到更準的方案。";
    var tempIdea = {
      id: 0, title: r.title + "（臨時預覽）", pitch: r.pitch,
      platform: r.platformName, aiCapability: r.aiCapability, scene: r.scene,
      hardware: r.hardware || result.bom.map(function (b) { return b.name; }).join(" + "),
      aiApproach: r.aiApproach || r.platformReason,
      mvpSteps: r.mvpSteps || r.steps.map(function (s, i) { return (i + 1) + ". " + s.title + "：" + s.detail; }).join("\n"),
      risks: r.risks.join("；"), bom: result.bom, difficulty: r.difficulty,
      feasibility: r.scores.feasibility, fun: r.scores.fun, usefulness: r.scores.usefulness,
      status: "idea", simStatus: "unverified", simCheckedAt: "", simNote: "",
      procureStatus: "not_started", procureNote: "臨時預覽未入庫，存檔到工作台後進入採購流程",
      assemblySteps: [], solderNotes: "", finishedAt: "", finishedNote: "",
      tags: "需求拆解臨時卡 · 未入庫" + (r.tags ? " · " + r.tags : "")
    };
    var cost = costScore(result.bom);
    var html =
      '<p class="gen-match">' + matchLine + "</p>" +
      '<div class="gen-grid">' +
      '<div class="gen-sec"><h3>功能需求拆解</h3><ul>' +
        result.funcs.map(function (f) { return "<li>" + esc(f) + "</li>"; }).join("") + "</ul>" +
        (result.constraints.length ? '<p class="muted">約束處理：' +
          result.constraints.map(function (c) { return esc(c.label) + "——" + esc(c.note); }).join("；") + "</p>" : "") +
      "</div>" +
      '<div class="gen-sec"><h3>推薦平台</h3><p class="gen-platform">' + esc(r.platformName) +
        (r.board ? ' <span style="font-size:14px;color:var(--muted)">' + esc(r.board) + "</span>" : "") +
        "</p><p>" + esc(r.platformReason) + "</p>" +
        (r.tradeoffs ? '<p class="muted">取捨總覽：' + esc(r.tradeoffs) + "</p>" : "") +
        (r.alternatives.length ? '<p class="muted">備選：' + r.alternatives.map(function (a) {
          return esc(a.name) + "——" + esc(a.tradeoff); }).join("；") + "</p>" : "") + "</div>" +
      '<div class="gen-sec wide"><h3>BOM 預估單（核心件 / 輔料 / 可選件，價格冊實價匹配）</h3>' +
        '<div class="bom-copy-row"><button type="button" class="bom-copy-btn" id="genBomCopyBtn">複製 BOM 清單</button>' +
        '<span class="bom-copy-status" id="genBomCopyStatus" aria-live="polite"></span></div>' +
        bomTable(result.bom) + "</div>" +
      '<div class="gen-sec"><h3>實現步驟（五段工作流）</h3><ol class="gen-steps">' +
        r.steps.map(function (s, i) {
          return '<li class="' + (i === 0 ? "done" : i === 1 ? "cur" : "") + '"><span class="st">' +
            (i + 1) + " " + esc(s.stage) + "</span><span><b>" + esc(s.title) + "</b>：" + esc(s.detail) +
            (s.gate ? '<br><span class="muted">閘門：' + esc(s.gate) + "</span>" : "") + "</span></li>";
        }).join("") +
      "</ol></div>" +
      '<div class="gen-sec"><h3>風險與替代</h3><ul>' +
        r.risks.map(function (x) { return "<li>" + esc(x) + "</li>"; }).join("") + "</ul>" +
        '<p class="muted">替代平台見「推薦平台」備選；零件可在價格冊搜同類替代，合計隨之變化。</p></div>' +
      "</div>" +
      '<article class="proj idea gen-preview" tabindex="0" role="button" aria-haspopup="dialog" aria-label="預覽臨時點子五段詳情">' +
        '<div class="proj-head"><div class="name">' + esc(r.title) + '</div><div class="total">' +
          (t.priced ? range(t.low, t.high) : "待核實") + "</div></div>" +
        '<div class="tags" style="margin:8px 0"><span class="tag cat">' + esc(r.platformName) + '</span>' +
          '<span class="tag cat">' + esc(r.aiCapability) + '</span><span class="tag cat">' + esc(r.scene) + '</span>' +
          '<span class="tag warn">臨時預覽 · 未入庫</span><span class="tag">創意完成 · 仿真待跑</span></div>' +
        '<div class="note" style="-webkit-line-clamp:3">' + esc(r.pitch) + "</div>" +
        '<div class="scores">' + scoreBar("可行", r.scores.feasibility) + scoreBar("趣味", r.scores.fun) +
          scoreBar("實用", r.scores.usefulness) + scoreBar("成本", cost) + "</div>" +
        '<div class="stagebar">' + STAGE_NAMES.map(function (n, i) {
          return '<div class="' + (i === 0 ? "done" : i === 1 ? "current" : "") + '"><i></i>' + n + (i === 0 ? " ✓" : "") + "</div>";
        }).join("") + "</div>" +
        '<p class="next-line"><span class="nxt"><b>下一步：</b>存檔到工作台後建 iterx 項目跑仿真驗證</span>' +
          '<span class="stars">' + "★".repeat(r.difficulty) + "☆".repeat(5 - r.difficulty) + "</span></p>" +
        '<div class="card-hint">點擊預覽五段詳情 →（公開版不入庫，去工作台存檔）</div>' +
      "</article>";
    var out = $("genOut");
    out.innerHTML = html;
    var copyBtn = out.querySelector("#genBomCopyBtn"),
        copyStatus = out.querySelector("#genBomCopyStatus");
    if (copyBtn) copyBtn.addEventListener("click", function () {
      copyBomText(bomCopyText(r.title, result.bom, result.input), copyBtn, copyStatus);
    });
    var card = out.querySelector(".gen-preview");
    var openTemp = function () {
      currentIdeaId = null;
      openDrawer(function () { renderIdea(tempIdea); }, "", card);
    };
    card.addEventListener("click", openTemp);
    card.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); openTemp(); }
    });
  }
  /* 三檔拆解：1 本地規則（默認） 2 BYOK 多廠商（key 只存本機 localStorage，瀏覽器直連廠商
     OpenAI 兼容接口；CORS 不通的廠商走自部署中轉 scripts/decompose_relay.py）
     3 網站服務器中轉（預留：window.OHB_DECOMPOSE_API 或 meta[name=ohb-decompose-api]，默認空=不啓用，前端無 key） */
  var BYOK_PROVIDERS = {
    xai:      {label: "Grok（xAI）", base: "https://api.x.ai/v1", model: "grok-4.1-fast", cors: "direct"},
    deepseek: {label: "DeepSeek", base: "https://api.deepseek.com/v1", model: "deepseek-chat", cors: "relay"},
    openai:   {label: "OpenAI", base: "https://api.openai.com/v1", model: "gpt-4o-mini", cors: "direct"},
    qwen:     {label: "通義千問", base: "https://dashscope.aliyuncs.com/compatible-mode/v1", model: "qwen-plus", cors: "relay"},
    zhipu:    {label: "智譜 GLM", base: "https://open.bigmodel.cn/api/paas/v4", model: "glm-4-flash", cors: "relay"},
    kimi:     {label: "月之暗面 Kimi", base: "https://api.moonshot.cn/v1", model: "moonshot-v1-8k", cors: "relay"},
    custom:   {label: "自定義端點", base: "", model: "", cors: "unknown"}
  };
  var genInput = $("genInput"), genGo = $("genGo");
  if (genInput && genGo) {
    var genMode = "local";
    var genError = $("genError");
    var showGenError = function (msg) {
      if (!genError) return;
      genError.textContent = msg || ""; genError.hidden = !msg;
    };
    var serverApi = (window.OHB_DECOMPOSE_API || "") ||
      ((document.querySelector('meta[name="ohb-decompose-api"]') || {}).content || "");
    var keyInput = $("genKey"), modelInput = $("genModel"), keyStatus = $("genKeyStatus"),
        providerSel = $("genProvider"), baseInput = $("genBaseUrl"), providerNote = $("genProviderNote");
    var lsGet = function (k) { try { return localStorage.getItem(k) || ""; } catch (e) { return ""; } };
    /* 兼容舊版 Grok 單廠商存儲 */
    var storedKey = function () { return lsGet("ohb-byok-key") || lsGet("ohb-grok-key"); };
    var curProvider = function () {
      var id = (providerSel && providerSel.value) || lsGet("ohb-byok-provider") || "xai";
      return BYOK_PROVIDERS[id] ? id : "xai";
    };
    var applyProvider = function (id, keepCustom) {
      var p = BYOK_PROVIDERS[id] || BYOK_PROVIDERS.xai;
      if (providerSel) providerSel.value = id;
      if (baseInput && !(keepCustom && baseInput.value.trim())) baseInput.value = p.base;
      if (modelInput && !(keepCustom && modelInput.value.trim())) modelInput.value = p.model;
      if (providerNote) providerNote.textContent = p.cors === "direct"
        ? p.label + "：瀏覽器可直連（接口允許跨域），填 Key 即可拆解。模型名可改。"
        : p.cors === "relay"
        ? p.label + "：官方接口通常不允許瀏覽器跨域直連，頁面直連大概率被 CORS 攔截。" +
          "請自部署中轉腳本 scripts/decompose_relay.py（Key 放服務器環境變量 AI_API_KEY、" +
          "AI_BASE_URL=" + p.base + "、AI_MODEL=" + p.model + "），再把上方接口地址改成你的中轉地址；" +
          "或先直連試一次，失敗會自動降級本地規則。"
        : "自定義 OpenAI 兼容端點：填 base_url（如 https://api.example.com/v1）、模型名與 Key。" +
          "端點需允許瀏覽器跨域（CORS），否則請自部署 scripts/decompose_relay.py 中轉後填中轉地址。";
    };
    var refreshKeyStatus = function () {
      if (keyStatus) keyStatus.textContent = storedKey()
        ? "已保存 Key 到本機瀏覽器（不顯示明文），可直接拆解；點「清除」立即刪除 Key 與配置。"
        : "尚未保存 Key：選廠商、填 Key 後點「保存到本機」，或只填不保存直接拆解（刷新即忘）。未配置時默認本地規則。";
    };
    /* 初始化：恢復已存配置（無則 Grok 預設） */
    (function () {
      var savedId = lsGet("ohb-byok-provider") || "xai";
      applyProvider(BYOK_PROVIDERS[savedId] ? savedId : "xai", false);
      if (baseInput && lsGet("ohb-byok-base")) baseInput.value = lsGet("ohb-byok-base");
      if (modelInput && (lsGet("ohb-byok-model") || lsGet("ohb-grok-model")))
        modelInput.value = lsGet("ohb-byok-model") || lsGet("ohb-grok-model");
      if (providerSel) providerSel.addEventListener("change", function () {
        applyProvider(providerSel.value, false); showGenError(""); refreshKeyStatus();
      });
    })();
    document.querySelectorAll("[data-gen-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        genMode = btn.dataset.genMode;
        document.querySelectorAll("[data-gen-mode]").forEach(function (b) {
          b.setAttribute("aria-pressed", String(b === btn)); });
        $("genPanelByok").hidden = genMode !== "byok";
        $("genPanelServer").hidden = genMode !== "server";
        if (genMode === "server" && serverApi)
          $("genServerStatus").textContent = "網站 AI 中轉已配置，可直接拆解（Key 在服務器端，前端不接觸）。";
        showGenError("");
        refreshKeyStatus();
      });
    });
    if ($("genKeySave")) $("genKeySave").addEventListener("click", function () {
      var k = keyInput.value.trim() || storedKey();
      if (!k) { showGenError("先填入你的 API Key 再保存。"); keyInput.focus(); return; }
      if (baseInput && !/^https:\/\//.test(baseInput.value.trim())) {
        showGenError("接口地址需以 https:// 開頭（如 https://api.deepseek.com/v1）。"); baseInput.focus(); return;
      }
      if (modelInput && !modelInput.value.trim()) {
        showGenError("先填模型名（如 deepseek-chat / gpt-4o-mini）。"); modelInput.focus(); return;
      }
      try {
        localStorage.setItem("ohb-byok-key", k);
        localStorage.setItem("ohb-byok-provider", curProvider());
        localStorage.setItem("ohb-byok-base", (baseInput && baseInput.value.trim()) || "");
        localStorage.setItem("ohb-byok-model", (modelInput && modelInput.value.trim()) || "");
        localStorage.removeItem("ohb-grok-key"); localStorage.removeItem("ohb-grok-model");
      } catch (e) { showGenError("瀏覽器拒絕保存（隱私模式？），可只填不保存直接拆解。"); return; }
      keyInput.value = ""; showGenError(""); refreshKeyStatus();
    });
    if ($("genKeyClear")) $("genKeyClear").addEventListener("click", function () {
      try { ["ohb-byok-key","ohb-byok-provider","ohb-byok-base","ohb-byok-model",
             "ohb-grok-key","ohb-grok-model"].forEach(function (k) { localStorage.removeItem(k); }); } catch (e) {}
      if (keyInput) keyInput.value = "";
      applyProvider("xai", false);
      showGenError(""); refreshKeyStatus();
    });
    var GEN_PROMPT = "你是硬件點子拆解助手（hardware-idea-decompose）。把用户的一句話想法拆成結構化點子草稿，" +
      "只輸出一個 JSON 對象，不要 Markdown 代碼圍欄，不要解釋。字段：" +
      "{titleTemplate,pitchTemplate,scene,aiCapability,platform:{recommended,recommendedBoard,reason," +
      "alternatives:[{platform,board,tradeoff}],tradeoffs},hardware,aiApproach,functions:[string]," +
      "parts:[{name,qty,role,kind,optional}],steps:[{stage,title,detail,gate} 共5段：創意/仿真/採購/組裝/成品]," +
      "risks:[string],scoreSuggestion:{difficulty,feasibility,fun,usefulness},tags}。" +
      "parts 用可購買的通用模塊名（如 ESP32-S3 開發板、INMP441 麥克風模塊），不要寫價格（價格由本地價格冊匹配，不編價）；" +
      "parts.kind 只能取 core/aux/optional：核心件 core，輔料（麵包板/杜邦線/螺絲/紮帶/熱縮管/焊錫/膠帶/排針/跳線等接線與固定件）aux，" +
      "可有可無的增強件 optional 且 optional=true（可選件另計、不進整機預估）；" +
      "枚舉詞表：scene 只能取 家居/桌面/陽台/户外/機器人/可穿戴；aiCapability 只能取 視覺識別/傳感分析/大模型對話/健康分析/內容生成/本地大模型；" +
      "platform.recommended 優先取 ESP32/Seeed XIAO/M5Stack/樹莓派/Jetson/RK3588/國產AI板/AI攝像頭模組/語音模塊/Arduino/micro:bit，確需其他平台在 reason 説明；" +
      "便宜檔優先：默認先用 ESP32/Seeed XIAO 等低成本平台驗證、整機儘量壓到 ¥100 內，只有本地大模型/實時視覺等硬需求才推薦樹莓派/Jetson/RK3588 等貴檔，" +
      "並在 tradeoffs 説明貴在哪、便宜替代是什麼；" +
      "複合需求（一條想法含多個場景/功能）安全優先：門禁/報警/漏水/燃氣/跌倒等安全相關功能作主線，其餘作組合需求補零件，不為次要功能犧牲安全鏈路；" +
      "仿真段寫 iterx check/build/sim 驗證點與採購閘門；平台推薦要給理由與備選取捨。";
    var parseAiJson = function (text) {
      var m = String(text || "").match(/\{[\s\S]*\}/);
      if (!m) throw new Error("AI 返回內容不是 JSON，換個説法再試。");
      return JSON.parse(m[0]);
    };
    var renderAiResult = function (obj, sourceLabel, input) {
      var rule = genNormalize(obj);
      var bom = [];
      (rule.parts || []).forEach(function (x) {
        var p = partByName[x.name] || matchPart(x.name);
        var isOpt = !!x.optional || x.kind === "optional";
        bom.push({name: x.name, qty: x.qty || 1, optional: isOpt,
          kind: x.kind || (isOpt ? "optional" : ""), role: x.role || "",
          priceLow: x.priceLow != null ? x.priceLow : (p ? p.priceLow : null),
          priceHigh: x.priceHigh != null ? x.priceHigh : (p ? p.priceHigh : null),
          sourceUrl: x.sourceUrl || (p ? p.sourceUrl : ""),
          sourceLabel: x.sourceLabel || (p ? (p.sourceLabel || "") : ""),
          checkedAt: x.checkedAt || (p ? (p.checkedAt || "") : ""),
          note: (x.role || "") +
            (isOpt && !/可選|可选/.test(String(x.role || "")) ? "（可選）" : "")});
      });
      genRender({input: input, primary: rule, secondary: [], constraints: [],
        hits: [sourceLabel], funcs: rule.functions || [rule.pitch,
          rule.hardware ? "硬件構成：" + rule.hardware : "",
          rule.aiApproach ? "AI 路線：" + rule.aiApproach : ""].filter(Boolean),
        bom: bom.slice(0, 10)});
    };
    var runGen = function () {
      var v = genInput.value.trim();
      if (!v) { genInput.focus(); return; }
      showGenError("");
      if (genMode === "local") { genRender(genAnalyze(v)); return; }
      if (genMode === "server" && !serverApi) {
        showGenError("網站 AI 檔尚未啓用（預留接口未配置）。請先用本地規則，或切到「我的 API Key」填自己的 Key 拆解。");
        return;
      }
      var key = genMode === "byok" ? ((keyInput && keyInput.value.trim()) || storedKey()) : "";
      var byokBase = ((baseInput && baseInput.value.trim()) || BYOK_PROVIDERS[curProvider()].base).replace(/\/+$/, "");
      var byokModel = (modelInput && modelInput.value.trim()) || BYOK_PROVIDERS[curProvider()].model;
      if (genMode === "byok" && !key) {
        showGenError("還沒有 API Key：選廠商填入自己的 Key（只存本機瀏覽器）再拆解，或切回本地規則（無 Key 可用）。");
        if (keyInput) keyInput.focus();
        return;
      }
      if (genMode === "byok" && (!/^https:\/\//.test(byokBase) || !byokModel)) {
        showGenError("接口地址或模型名沒填好：base_url 需 https:// 開頭，模型名不能為空。");
        return;
      }
      if (typeof fetch !== "function") { showGenError("當前瀏覽器不支持 fetch，無法直連 AI 接口，請用本地規則。"); return; }
      genGo.disabled = true; var oldText = genGo.textContent; genGo.textContent = "拆解中…";
      var done = function () { genGo.disabled = false; genGo.textContent = oldText; };
      var req = genMode === "byok"
        ? fetch(byokBase + "/chat/completions", {
            method: "POST",
            headers: {"Content-Type": "application/json", "Authorization": "Bearer " + key},
            body: JSON.stringify({model: byokModel,
              temperature: 0.4,
              messages: [{role: "system", content: GEN_PROMPT}, {role: "user", content: v}]})
          })
        : fetch(serverApi, {method: "POST", headers: {"Content-Type": "application/json"},
            body: JSON.stringify({input: v})});
      req.then(function (res) {
        if (!res.ok) throw new Error("接口返回 HTTP " + res.status +
          (res.status === 401 || res.status === 403 ? "：Key 無效或無權限，檢查 Key 是否填對、賬户是否開通。" :
           res.status === 404 ? "：接口地址或模型名可能不對，檢查 base_url 與模型配置。" :
           res.status === 429 ? "：請求太頻繁或額度不足，稍後再試。" : "，稍後再試或切回本地規則。"));
        return res.json();
      }).then(function (data) {
        done();
        if (genMode === "byok") {
          var content = data && data.choices && data.choices[0] && data.choices[0].message
            ? data.choices[0].message.content : "";
          renderAiResult(parseAiJson(content), BYOK_PROVIDERS[curProvider()].label + " AI 拆解（BYOK）", v);
        } else {
          renderAiResult(data.result || data, "網站 AI 拆解", v);
        }
      }).catch(function (e) {
        done();
        var why = e && e.message ? e.message : "網絡錯誤";
        if (genMode === "byok" && /failed to fetch|networkerror|load failed/i.test(why))
          why += "（多為該廠商接口不允許瀏覽器跨域 CORS：請自部署 scripts/decompose_relay.py 中轉後把接口地址改成中轉地址）";
        showGenError("AI 拆解沒成功：" + why + " 已自動降級本地規則拆解（結果見下）。");
        genRender(genAnalyze(v));
      });
    };
    genGo.addEventListener("click", runGen);
    genInput.addEventListener("keydown", function (e) { if (e.key === "Enter") runGen(); });
    document.querySelectorAll("[data-gen-example]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        genInput.value = btn.dataset.genExample; runGen();
      });
    });
    refreshKeyStatus();
  }

    /* ---------- 步驟引導向導 + 粘貼鏈接做同款（HW-WIZARD） ----------
     嚮導按 Skill 功能六問逐步引導，彙總成完整需求句喂現有拆解；
     鏈接同款只解析公開頁面元信息，自研實現、註明靈感來源。 */
  (function () {
    var genInputW = $("genInput"), genGoW = $("genGo");
    if (!genInputW || !genGoW || $("hwWizard")) return;
    var LINK_API = window.OHB_LINK_API || "";
    var STEPS = [
      {key:"what", q:"第 1 步 · 想做什麼？", hint:"一句話説清核心功能，或點一個接近的", multi:false, free:true,
       opts:["自動認鳥拍照","語音助手聊天","温濕度監測提醒","植物自動澆水","手勢門禁","在場感知燈光","桌面信息屏","智能小車"]},
      {key:"where", q:"第 2 步 · 用在哪？", hint:"使用場景決定防水、供電與體積", multi:false, free:true,
       opts:["陽台/户外","桌面","家居室內","門口","可穿戴","辦公","車載"]},
      {key:"sense", q:"第 3 步 · 要感知什麼？", hint:"可多選，沒有就跳過", multi:true, free:true,
       opts:["攝像頭畫面","聲音/語音","温濕度","人體在場","土壤濕度","光線","心率血氧","距離/手勢"]},
      {key:"act", q:"第 4 步 · 要執行/輸出什麼？", hint:"可多選", multi:true, free:true,
       opts:["手機推送提醒","屏幕顯示","語音播報","燈光控制","電機/舵機動作","繼電器開關","數據記錄報表"]},
      {key:"power", q:"第 5 步 · 怎麼供電？", hint:"户外與長續航要早定", multi:false, free:true,
       opts:["USB 插電","鋰電池","太陽能+電池","紐扣/乾電池","不確定，幫我選"]},
      {key:"net", q:"第 6 步 · 聯網需求？", hint:"離線優先更穩，雲端能力更強", multi:false, free:true,
       opts:["WiFi 聯網","藍牙連手機","完全離線","蜂窩網絡","不確定，幫我選"]},
      {key:"budget", q:"第 7 步 · 預算檔？", hint:"便宜檔先驗證核心鏈路", multi:false, free:true,
       opts:["100 元內便宜檔","100–300 元","300–800 元","800 元以上性能優先","先看 BOM 再定"]}
    ];
    var answers = {}, stepIdx = 0, lastStepIdx = 0;
    var host = document.createElement("div");
    host.innerHTML =
      '<div class="gen-modes seg" role="group" aria-label="描述方式">' +
      '<button type="button" data-hw-mode="quick" aria-pressed="true">一句話快捷</button>' +
      '<button type="button" data-hw-mode="wizard" aria-pressed="false">步驟引導</button>' +
      '<button type="button" data-hw-mode="link" aria-pressed="false">粘貼鏈接做同款</button></div>' +
      '<div class="gen-panel hw-panel" id="hwWizard" hidden></div>' +
      '<div class="gen-panel hw-panel" id="hwLink" hidden>' +
      '<label for="hwLinkUrl">產品 / 項目鏈接</label>' +
      '<div class="gen-row"><input id="hwLinkUrl" type="url" placeholder="粘貼電商商品、開源項目、視頻帖鏈接，如 https://github.com/…">' +
      '<button type="button" class="sparkbtn" id="hwLinkGo">解析並做同款</button></div>' +
      '<p class="gen-note">只解析公開頁面標題/描述等元信息，提取功能與形態後自研實現，不復制對方設計與素材，註明靈感來源；需登錄/付費頁面解析不了，會請你補一句描述。</p>' +
      '<div id="hwLinkManual" hidden><label for="hwLinkDesc">補一句：它是什麼、能做什麼</label>' +
      '<div class="gen-row"><input id="hwLinkDesc" type="text" maxlength="160" placeholder="如：桌面 AI 寵物，能語音聊天、屏幕表情、舵機轉頭">' +
      '<button type="button" class="sparkbtn" id="hwLinkManualGo">按描述做同款</button></div></div>' +
      '<div id="hwLinkSrc" aria-live="polite"></div></div>';
    var genBox = genInputW.closest(".gen") || genInputW.parentNode;
    var examples = genBox.querySelector(".gen-examples");
    if (examples) genBox.insertBefore(host, examples); else genBox.appendChild(host);
    var wiz = $("hwWizard"), linkPanel = $("hwLink");
    function setMode(m) {
      host.querySelectorAll("[data-hw-mode]").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.hwMode === m));
      });
      wiz.hidden = m !== "wizard";
      linkPanel.hidden = m !== "link";
      if (m === "wizard") renderStep();
    }
    host.querySelectorAll("[data-hw-mode]").forEach(function (b) {
      b.addEventListener("click", function () { setMode(b.dataset.hwMode); });
    });
    function summary() {
      var a = answers, parts = [];
      if (a.what) parts.push("想做" + a.what);
      if (a.where) parts.push("用在" + a.where);
      if (a.sense) parts.push("感知" + a.sense);
      if (a.act) parts.push("輸出" + a.act);
      if (a.power && !/^(不確定|不确定)/.test(a.power)) parts.push(a.power + "供電");
      if (a.net && !/^(不確定|不确定)/.test(a.net)) parts.push(a.net);
      if (a.budget) parts.push("預算" + a.budget);
      return parts.join("，").slice(0, 190);
    }
    function renderStep() {
      var dir = stepIdx > lastStepIdx ? " hw-anim-next" : stepIdx < lastStepIdx ? " hw-anim-prev" : "";
      lastStepIdx = stepIdx;
      wiz.classList.remove("hw-anim-next", "hw-anim-prev");
      if (dir) { void wiz.offsetWidth; wiz.classList.add(dir.trim()); }
      if (stepIdx >= STEPS.length) {
        var s = summary();
        wiz.innerHTML = '<p class="hw-q">彙總需求</p><p class="gen-note">' + esc(s) + "</p>" +
          '<div class="hw-nav"><button type="button" class="hw-btn" id="hwBack">← 改一改</button>' +
          '<button type="button" class="sparkbtn" id="hwRun">一鍵拆解出方案+BOM</button></div>';
        $("hwBack").addEventListener("click", function () { stepIdx = STEPS.length - 1; renderStep(); });
        $("hwRun").addEventListener("click", function () {
          genInputW.value = s; genGoW.click();
          var out = $("genOut"); if (out) out.scrollIntoView({behavior:"smooth", block:"start"});
        });
        return;
      }
      var st = STEPS[stepIdx], cur = answers[st.key] || "";
      var chips = st.opts.map(function (o) {
        var on = st.multi ? cur.split("、").indexOf(o) >= 0 : cur === o;
        return '<button type="button" class="hw-chip' + (on ? " on" : "") +
          '" data-hw-opt="' + esc(o) + '" aria-pressed="' + on + '">' + esc(o) + "</button>";
      }).join("");
      wiz.innerHTML =
        '<div class="hw-progress" role="progressbar" aria-valuenow="' + (stepIdx + 1) +
        '" aria-valuemax="' + STEPS.length + '"><span style="width:' +
        Math.round((stepIdx + 1) / STEPS.length * 100) + '%"></span></div>' +
        '<p class="hw-q">' + esc(st.q) + '</p><p class="gen-note">' + esc(st.hint) + "</p>" +
        '<div class="hw-chips">' + chips + "</div>" +
        '<div class="gen-row hw-free"><input id="hwFree" type="text" maxlength="60" placeholder="自由補充（可留空）" value="' +
        esc(st.multi || st.opts.indexOf(cur) >= 0 ? "" : cur) + '"></div>' +
        '<div class="hw-nav">' +
        (stepIdx > 0 ? '<button type="button" class="hw-btn" id="hwPrev">← 上一步</button>' : "") +
        '<button type="button" class="hw-btn" id="hwSkip">跳過</button>' +
        '<button type="button" class="sparkbtn" id="hwNext">' +
        (stepIdx === STEPS.length - 1 ? "看彙總" : "下一步 →") + "</button></div>" +
        (summary() ? '<p class="gen-note">已答：' + esc(summary()) + "</p>" : "");
      wiz.querySelectorAll("[data-hw-opt]").forEach(function (b) {
        b.addEventListener("click", function () {
          var o = b.dataset.hwOpt;
          if (st.multi) {
            var arr = (answers[st.key] || "").split("、").filter(Boolean);
            var i = arr.indexOf(o);
            if (i >= 0) arr.splice(i, 1); else arr.push(o);
            answers[st.key] = arr.join("、");
          } else answers[st.key] = o;
          renderStep();
        });
      });
      $("hwNext").addEventListener("click", function () {
        var free = $("hwFree").value.trim();
        if (free) answers[st.key] = st.multi
          ? [answers[st.key], free].filter(Boolean).join("、") : free;
        stepIdx++; renderStep();
      });
      $("hwSkip").addEventListener("click", function () { stepIdx++; renderStep(); });
      var prev = $("hwPrev");
      if (prev) prev.addEventListener("click", function () { stepIdx--; renderStep(); });
    }
    /* ---- 鏈接同款 ---- */
    function srcCard(meta, url) {
      var img = meta.image ? '<img class="hw-src-img" src="' + esc(meta.image) +
        '" alt="原款頁面預覽圖" loading="lazy" referrerpolicy="no-referrer">' : "";
      $("hwLinkSrc").innerHTML = '<div class="hw-src">' + img + "<div><b>" +
        esc(meta.title || url) + "</b>" +
        (meta.description ? '<p class="gen-note">' + esc(meta.description) + "</p>" : "") +
        '<p class="gen-note">靈感來源：<a href="' + esc(url) + '" target="_blank" rel="noopener noreferrer">' +
        esc(url) + "</a>。同款為自研實現：功能對齊、零件用價格冊通用模塊、外殼參數化自生成，與原款差異在拆解風險段説明。</p></div></div>";
    }
    function runClone(meta, url) {
      srcCard(meta, url);
      var desc = ("做同款：" + (meta.title || "") + "。" + (meta.description || "") +
        " 自研實現不復制設計素材，説明與原款差異。").replace(/\s+/g, " ").slice(0, 190);
      genInputW.value = desc; genGoW.click();
      var out = $("genOut"); if (out) out.scrollIntoView({behavior:"smooth", block:"start"});
    }
    function linkFail(url, why) {
      $("hwLinkSrc").innerHTML = '<p class="gen-error">鏈接解析沒成功（' + esc(why) +
        "）。可能是需登錄/付費或站點攔截，補一句描述照樣做同款。</p>";
      $("hwLinkManual").hidden = false;
      $("hwLinkDesc").focus();
    }
    function parseMetaHtml(html, url) {
      var doc = new DOMParser().parseFromString(html, "text/html");
      var pick = function (sel) { var el = doc.querySelector(sel); return el ? (el.content || el.textContent || "").trim() : ""; };
      return {title: pick('meta[property="og:title"]') || pick("title"),
        description: pick('meta[property="og:description"]') || pick('meta[name="description"]'),
        image: pick('meta[property="og:image"]')};
    }
    $("hwLinkGo").addEventListener("click", function () {
      var url = $("hwLinkUrl").value.trim();
      if (!/^https?:\/\//i.test(url)) { linkFail(url, "鏈接要以 http(s):// 開頭"); return; }
      var btn = $("hwLinkGo"); btn.disabled = true; btn.textContent = "解析中…";
      var done = function () { btn.disabled = false; btn.textContent = "解析並做同款"; };
      var req = LINK_API
        ? fetch(LINK_API, {method:"POST", headers:{"Content-Type":"application/json"},
            body: JSON.stringify({url: url})}).then(function (res) {
            return res.json().then(function (d) {
              if (!res.ok) throw new Error(d.error || ("HTTP " + res.status));
              return d;
            });
          })
        : fetch(url, {headers:{"Accept":"text/html"}}).then(function (res) {
            if (!res.ok) throw new Error("HTTP " + res.status);
            return res.text();
          }).then(function (html) { return parseMetaHtml(html, url); });
      req.then(function (meta) {
        done();
        if (!meta.title && !meta.description) { linkFail(url, "頁面沒給出標題/描述"); return; }
        runClone(meta, url);
      }).catch(function (e) { done(); linkFail(url, e && e.message ? e.message : "網絡錯誤"); });
    });
    $("hwLinkManualGo").addEventListener("click", function () {
      var url = $("hwLinkUrl").value.trim(), d = $("hwLinkDesc").value.trim();
      if (!d) { $("hwLinkDesc").focus(); return; }
      runClone({title: d, description: "用户補充描述的同款目標"}, url || "（用户未留鏈接）");
    });
  })();

  /* 深鏈：加載帶 #idea-N 自動打開 */
  var m0 = location.hash.match(/^#idea-(\d+)$/);
  if (m0) openIdea(parseInt(m0[1], 10), $("idea-" + m0[1]));
})();

// 搜索欄緊貼頂欄下沿：頂欄高度隨換行變化，動態同步偏移，內容永不從縫隙穿出
(function(){var bar=document.querySelector('.topbar');if(!bar)return;
function sync(){document.documentElement.style.setProperty('--topbar-h',bar.offsetHeight+'px');}
sync();window.addEventListener('resize',sync);
if(window.ResizeObserver)new ResizeObserver(sync).observe(bar);})();
</script>
<script>
/* 零件 3D 查看：價格冊卡片點開，GLB 懶加載（model-viewer CDN，失敗降級靜態圖） */
(function () {
  var CFG = window.OHB_DRAWER || {};
  var MODELS = CFG.models || {};
  function esc(s){return String(s==null?"":s).replace(/[&<>"]/g,function(c){
    return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
  function modelUrl(f){return CFG.asset==="site"
    ? "assets/hardware/models/"+String(f).split("/").pop() : f;}
  function loadMV(cb){
    if(window.__loadModelViewer){window.__loadModelViewer(cb);return;}
    if(window.customElements&&customElements.get("model-viewer")){cb(true);return;}
    var s=document.createElement("script");s.type="module";
    s.src=(CFG.asset==="site"?"assets/hardware/model-viewer.min.js":"assets/model-viewer.min.js");
    s.onload=function(){cb(!!(window.customElements&&customElements.get("model-viewer")));};
    s.onerror=function(){cb(false);};
    document.head.appendChild(s);
  }
  var modal=null;
  function close(){ if(modal){modal.remove();modal=null;document.body.style.overflow="";} }
  function kaataaUrl(m){var p=(m.kaataa&&m.kaataa.path)||"assets/kaataa-esp32s3/";
    var u=CFG.asset==="site"?p.replace(/^assets\//,"assets/hardware/"):p; return u+"?lang="+((typeof lang!=="undefined"&&lang==="en")?"en":"zh");}
  function open(slug,name,img){
    var m=MODELS[slug]; if(!m) return;
    if(!m.file&&m.kaataa){window.open(kaataaUrl(m),"_blank","noopener");return;}
    close();
    modal=document.createElement("div"); modal.className="m3d-overlay";
    modal.setAttribute("role","dialog"); modal.setAttribute("aria-modal","true");
    modal.setAttribute("aria-label",name+" 3D 查看");
    var hots=(m.hotspots||[]).map(function(h){
      var p=h.posMm||[0,5,0];
      return '<button type="button" class="mv-hot" slot="hotspot-'+esc(h.id)+
        '" data-m3d-hot="'+esc(h.id)+'" data-position="'+(p[0]/1000)+" "+(p[1]/1000)+" "+(p[2]/1000)+
        '" data-normal="0 '+(h.side==="back"?-1:1)+' 0" aria-label="查看：'+esc(h.name)+'">'+h.no+"</button>";
    }).join("");
    var index=(m.hotspots||[]).map(function(h){
      return '<button type="button" data-m3d-hot="'+esc(h.id)+'"><span class="no">'+h.no+"</span>"+
        esc(h.name)+(h.side==="back"?"（背面）":"")+"</button>";
    }).join("");
    modal.innerHTML='<div class="m3d-box"><div class="m3d-head"><div class="m3d-title"><b>'+esc(name)+
      ' · 3D 交互解析</b><span class="bv-tag">'+(m.board?esc(m.board)+" · ":"")+
      (m.grade?"分級 "+esc(({"official-step":"官方/開源 STEP","official-kicad-rebuild":"官方 KiCad 工程重建","official-shell-cad":"官方外殼 CAD","official-cad-rebuild":"官方 CAD 工程重建","parametric-rebuild":"參數化重建","photo-datasheet-rebuild":"照片與公開規格重建","fabharbor-3d":"FabHarbor 3D 展示"})[m.grade]||m.grade):(m.route==="ref"?"參考設計尺寸":"照片貼圖兜底"))+" · "+
      m.dimsMm[1]+"×"+m.dimsMm[0]+"mm · "+Math.round(m.bytes/1024)+' KB</span></div>'+
      '<span class="bv-tools"><button type="button" data-m3d-act="front">正面</button>'+
      '<button type="button" data-m3d-act="back">背面</button>'+
      '<button type="button" data-m3d-act="prev" aria-label="上一個組件">← 組件</button>'+
      '<button type="button" data-m3d-act="next" aria-label="下一個組件">組件 →</button>'+
      '<button type="button" data-m3d-act="hots" aria-pressed="true">熱點</button>'+
      '<button type="button" data-m3d-act="spin" aria-pressed="false">自動旋轉</button>'+
      '<button type="button" data-m3d-act="reset">總覽</button>'+
      (m.kaataa?'<a class="m3d-link" href="'+kaataaUrl(m)+'" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;padding:4px 10px;border:1px solid #0b7a6e;border-radius:999px;color:#0b7a6e;font-size:12px;text-decoration:none;background:rgba(11,122,110,.08)">"+esc(m.kaataa.label||"FabHarbor 3D 展示 ↗")+"</a>':"")+
      '<button type="button" data-m3d-act="lang" aria-label="切換語言 Switch language">EN</button>'+
        '<button type="button" data-m3d-act="close" aria-label="關閉">✕</button></span></div>'+
      '<div class="bv-stage m3d-stage"><model-viewer class="bv-mv" data-m3d-mv src="'+esc(modelUrl(m.file))+
      '" alt="'+esc(name)+' 3D 重建模型" camera-controls touch-action="pan-y" camera-orbit="-35deg 62deg auto" '+
      'min-camera-orbit="auto 8deg auto" max-camera-orbit="auto 172deg auto" shadow-intensity="1" '+
      'shadow-softness="0.85" exposure="1.12" environment-image="neutral" loading="eager" reveal="auto">'+hots+
      '<div class="bv-loading" slot="poster"><div class="bv-skel" aria-hidden="true"></div><span>正在加載 3D 模型…</span></div></model-viewer><span class="drag-hint">拖動旋轉 · 滾輪 / 雙指縮放 · 點編號看特寫</span></div>'+
      '<div class="bv-body"><div class="bv-index"><h5>組件索引</h5>'+index+'</div>'+
      '<div class="bv-detail" data-m3d-detail></div></div>'+
      '<div class="bv-note">3D 重建演示，非官方渲染。'+
      (m.board?"板型："+esc(m.board)+"。":"")+(m.grade?"來源分級："+esc(({"official-step":"官方/開源 STEP","official-kicad-rebuild":"官方 KiCad 工程重建","official-shell-cad":"官方外殼 CAD","official-cad-rebuild":"官方 CAD 工程重建","parametric-rebuild":"參數化重建","photo-datasheet-rebuild":"照片與公開規格重建","fabharbor-3d":"FabHarbor 3D 展示"})[m.grade]||m.grade)+"（"+esc(m.grade)+"）。":"")+
      "數據來源："+esc(m.source)+"。參數以官方文檔 / BOM 為準。"+(m.kaataa?" "+esc(m.kaataa.note||("FabHarbor 3D 展示（"+(m.kaataa.board||name)+"）"))+"，點上方按鈕打開。":"")+"</div></div>";
    document.body.appendChild(modal); document.body.style.overflow="hidden";
    var mv=modal.querySelector("[data-m3d-mv]"),detail=modal.querySelector("[data-m3d-detail]");
    var flipped=false,theta=-35,phi=62,curId=null,hotsOn=true;
    function select(id){
      var h=(m.hotspots||[]).filter(function(x){return x.id===id;})[0]; if(!h) return;
      curId=id;
      modal.querySelectorAll("[data-m3d-hot]").forEach(function(el){
        el.classList.toggle("sel",el.dataset.m3dHot===id);});
      detail.innerHTML="<h4>"+h.no+" · "+esc(h.name)+"</h4><p>"+esc(h.desc||"")+"</p>";
      if((h.side==="back")!==flipped) flip();
      if(mv&&h.posMm){ mv.cameraTarget=(h.posMm[0]/1000)+"m "+(h.posMm[1]/1000)+"m "+(h.posMm[2]/1000)+"m";
        var r=Math.max(0.055,Math.max(m.dimsMm[0],m.dimsMm[1])*1.15/1000);
        mv.cameraOrbit=theta+"deg "+phi+"deg "+r+"m"; }
    }
    function flip(){ flipped=!flipped; phi=flipped?118:62; theta+=180;
      if(mv) mv.cameraOrbit=theta+"deg "+phi+"deg auto"; }
    function setFace(back){ if(back!==flipped) flip(); }
    function step(dir){ var hs=m.hotspots||[]; if(!hs.length) return;
      var i=hs.map(function(x){return x.id;}).indexOf(curId);
      select(hs[(i+dir+hs.length)%hs.length].id); }
    modal.querySelectorAll("[data-m3d-hot]").forEach(function(el){
      el.addEventListener("click",function(e){e.stopPropagation();select(el.dataset.m3dHot);});});
    modal.querySelectorAll("[data-m3d-act]").forEach(function(btn){
      btn.addEventListener("click",function(){
        var a=btn.dataset.m3dAct;
        if(a==="close") close();
          else if(a==="lang"){m3dLang=m3dLang==="en"?"zh":"en";applyM3dLang();}
        else if(a==="lang"){m3dLang=m3dLang==="en"?"zh":"en";applyM3dLang();}
        else if(a==="front") setFace(false);
        else if(a==="back") setFace(true);
        else if(a==="prev") step(-1);
        else if(a==="next") step(1);
        else if(a==="hots"){ hotsOn=!hotsOn; btn.setAttribute("aria-pressed",String(hotsOn));
          modal.querySelectorAll(".mv-hot").forEach(function(el){el.style.display=hotsOn?"":"none";}); }
        else if(a==="reset"&&mv){ mv.cameraTarget="auto auto auto";
          mv.cameraOrbit=theta+"deg "+phi+"deg auto"; }
        else if(a==="spin"&&mv){mv.autoRotate=!mv.autoRotate;
          btn.setAttribute("aria-pressed",String(mv.autoRotate));}
      });});
    var M3D_I18N={zh:{title:" · 3D 交互解析",front:"正面",back:"背面",prev:"← 組件",next:"組件 →",hots:"熱點",spin:"自動旋轉",reset:"總覽",hint:"拖動旋轉 · 滾輪 / 雙指縮放 · 點編號看特寫",index:"組件索引",lang:"EN"},en:{title:" · 3D Interactive Explorer",front:"Front",back:"Back",prev:"← Part",next:"Part →",hots:"Hotspots",spin:"Auto-rotate",reset:"Overview",hint:"Drag to rotate · Scroll / pinch to zoom · Tap a number for close-up",index:"Components",lang:"中文"}};
    var m3dLang=(typeof lang!=="undefined"&&lang==="en")?"en":"zh";
    function applyM3dLang(){var t=M3D_I18N[m3dLang];var b=modal.querySelector(".m3d-title b");if(b)b.textContent=name+t.title;
      modal.querySelectorAll("[data-m3d-act]").forEach(function(el){var a=el.dataset.m3dAct;if(t[a])el.textContent=t[a];});
      var hint=modal.querySelector(".drag-hint");if(hint)hint.textContent=t.hint;
      var h5=modal.querySelector(".bv-index h5");if(h5)h5.textContent=t.index;}
    modal.addEventListener("click",function(e){ if(e.target===modal) close(); });
    document.addEventListener("keydown",function escKey(e){
      if(!modal){document.removeEventListener("keydown",escKey);return;}
      if(e.key==="Escape"){close();document.removeEventListener("keydown",escKey);}
      else if(e.key==="f"||e.key==="F") flip();
      else if(e.key==="ArrowRight") step(1);
      else if(e.key==="ArrowLeft") step(-1);});
    applyM3dLang();
    if(mv) mv.addEventListener("error",function(){
      if(mv&&mv.isConnected) mv.outerHTML='<div class="bv-loading">3D 模型加載失敗，先看實拍圖：'+
        (img?'<br><img src="'+esc(img)+'" alt="'+esc(name)+' 實拍圖" style="max-width:100%;max-height:260px">':"")+"</div>";
    });
    loadMV(function(ok){
      if(!ok&&mv&&mv.isConnected) mv.outerHTML='<div class="bv-loading">3D 組件加載失敗（網絡），先看實拍圖：'+
        (img?'<br><img src="'+esc(img)+'" alt="'+esc(name)+' 實拍圖" style="max-width:100%;max-height:260px">':"")+"</div>";
    });
    if(m.hotspots&&m.hotspots[0]){var h0=m.hotspots[0];curId=h0.id;
      modal.querySelectorAll("[data-m3d-hot]").forEach(function(el){el.classList.toggle("sel",el.dataset.m3dHot===h0.id);});
      detail.innerHTML="<h4>"+h0.no+" · "+esc(h0.name)+"</h4><p>"+esc(h0.desc||"")+"</p><p>點編號或左側索引看特寫，拖動旋轉。</p>";}
  }
  document.addEventListener("click",function(e){
    var b=e.target.closest("[data-model3d]"); if(!b) return;
    e.preventDefault();
    open(b.dataset.model3d,b.dataset.model3dName||b.dataset.model3d,b.dataset.model3dImg||"");
  });
})();
</script>
<script>
/* 頂部三 Tab：BOM 價格冊默認打開 / AI 硬件創意流水線 / PCB 下單前檢查卡（動手實驗室為獨立頁 lab.html） */
(function(){
  var tabs=document.querySelectorAll("[data-main-tab]");
  var panels={bom:document.getElementById("panel-bom"),pipeline:document.getElementById("panel-pipeline"),pcb:document.getElementById("panel-pcb")};
  if(!tabs.length||!panels.bom||!panels.pipeline) return;
  var pill=document.querySelector(".maintabs-pill");
  function movePill(){
    var cur=document.querySelector('[data-main-tab][aria-selected="true"]');
    if(!pill||!cur) return;
    pill.style.left=cur.offsetLeft+"px"; pill.style.width=cur.offsetWidth+"px";
  }
  function show(name,scroll){
    if(!panels[name]) name="bom";
    tabs.forEach(function(b){
      var on=b.dataset.mainTab===name;
      b.setAttribute("aria-selected",String(on));
      b.tabIndex=on?0:-1;
    });
    Object.keys(panels).forEach(function(k){if(panels[k])panels[k].hidden=k!==name;});
    movePill();
    if(scroll){
      var mt=document.querySelector(".maintabs");
      if(mt) window.scrollTo({top:mt.getBoundingClientRect().top+window.scrollY-
        (parseInt(getComputedStyle(document.documentElement).getPropertyValue("--topbar-h"))||61)-4,
        behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"auto":"smooth"});
    }
  }
  window.__ohbShowTab=show; window.__ohbMovePill=movePill;
  tabs.forEach(function(b){b.addEventListener("click",function(){show(b.dataset.mainTab,true);});});
  var tablist=document.querySelector(".maintabs");
  if(tablist) tablist.addEventListener("keydown",function(e){
    var list=Array.prototype.slice.call(tabs);
    var i=list.indexOf(document.activeElement); if(i<0) return;
    var j=null;
    if(e.key==="ArrowRight") j=(i+1)%list.length;
    else if(e.key==="ArrowLeft") j=(i-1+list.length)%list.length;
    else if(e.key==="Home") j=0;
    else if(e.key==="End") j=list.length-1;
    if(j==null) return;
    e.preventDefault(); list[j].focus(); show(list[j].dataset.mainTab,false);
  });
  window.addEventListener("resize",movePill);
  requestAnimationFrame(movePill); setTimeout(movePill,350);
  var PIPELINE_HASH=/^#(idea-[0-9]+|ext-[0-9]+|gen-sec|spark-sec|ideas-sec|external-sec|sim-sec|asm-sec|finished-sec)$/;
  function fromHash(){
    var h=location.hash||"";
    if(h==="#pcb-check") show("pcb",false);
    else if(PIPELINE_HASH.test(h)) show("pipeline",false);
    else if(/^#(parts-sec|parts-sec-title|examples-sec)/.test(h)) show("bom",false);
  }
  window.addEventListener("hashchange",fromHash);
  document.addEventListener("click",function(e){
    var a=e.target.closest('a[href^="#"]'); if(!a) return;
    var h=a.getAttribute("href");
    if(h==="#pcb-check") show("pcb",false);
    else if(PIPELINE_HASH.test(h)) show("pipeline",false);
    else if(/^#(parts-sec|parts-sec-title|examples-sec)/.test(h)) show("bom",false);
  });
  fromHash();
})();
</script>
<!-- ohb-i18n: 中英雙語切換（輕量字典，默認中文，localStorage 記憶） -->
<style>
#ohbLangBtn{white-space:nowrap;flex:none;display:inline-flex;align-items:center;gap:4px;min-height:40px;padding:8px 12px;border:1px solid var(--line,#d9e1dc);border-radius:999px;background:var(--surface,#fff);color:var(--ink,#16211c);cursor:pointer;font-size:14px;font-weight:700}
#ohbLangBtn:hover{background:var(--surface2,#eef2f0)}
select#ohbLangBtn{max-width:104px;font-family:inherit}
</style>
<script>
(function(){
"use strict";
var KEY="ohb-lang";
var lang="zh";
try{lang=localStorage.getItem(KEY)||"zh";}catch(e){}
if(["zh","en","ja","ko"].indexOf(lang)<0)lang="zh";
/* 精確整句字典（UI 文案） */
var EXACT={
/* 宣傳圖文字層（底圖無字，文字走字典） */
"由一粒元器件，到一座智慧工廠。":"From a single component to a smart factory.",
"項元器件 · 66 件有文檔依據 3D":"parts · 66 with documented 3D",
"項 Amazon 美元價已核":"Amazon prices checked",
"五段":"5 steps",
"創意到成品流水線":"idea to finished product",
"一句話拆解創意 → 方案 + BOM 預估單":"Describe it in one line → plan + BOM estimate",
"高精度 3D · FabHarbor 3D 展示":"High-detail 3D · FabHarbor 3D showcase",
"ESP32-S3 開發板  ¥10.4–18":"ESP32-S3 dev board  ¥10.4–18",
"FabHarbor · 智造港":"FabHarbor",
"由一粒元器件，":"From a single component, ",
"到一座智慧工廠。":"to a smart factory.",
"收起":"Collapse",
"展開":"Expand",
"先算錢，再下單":"Price it before you order",
"拆一個想法看看 →":"Break down an idea →",
"我們相信，做硬件應該像做軟件一樣簡單。今天，AI 能陪一個想法，走完從靈感到成品的路。":"We believe building hardware should be as easy as building software. Today, AI can walk an idea all the way from spark to finished product.","以前做硬件，要查價格、選芯片、畫板子，錯一步就白花錢，想法大多停在想法。現在 AI 能拆需求、挑零件、算總價，買之前先跑仿真。剩下的，就是動手組裝。":"Building hardware used to mean pricing parts, picking chips and laying out boards — one wrong step and the money was wasted, so most ideas stayed ideas. Now AI can break the idea down, pick parts, add up the cost and simulate it before you buy. What's left is assembling it with your hands.",
"1215+ 項零件帶圖帶價 · 整機 BOM · 零件 3D":"1215+ parts with photos & prices · full-build BOMs · part 3D",
"創意 → 仿真 → 採購 → 組裝 → 成品":"Idea → Simulate → Buy → Assemble → Finished",
"主視圖切換":"Main view","一鍵部署 ▾":"Deploy ▾","買前驗證":"Before you buy",
"項零件都有實拍圖，有開源文檔依據的才做 3D":"parts with photos; 3D only where documented",
"項，價格我查到了":"prices I tracked down",
"我攢的點子 + 別人的項目":"my ideas + other people's projects",
"5 段":"5 stages",
"從想法到做完":"from idea to finished",
"清除搜索":"Clear search",
"重置篩選":"Reset filters",
"回到頂部":"Back to top",
"拖動旋轉 · 滾輪 / 雙指縮放":"Drag to rotate · scroll / pinch to zoom",
"智造港":"智造港",
"由一粒元器件，到一座智慧工廠":"From a single component to a smart factory",
"BOM 價格冊":"BOM Price Book","PCB 下單前檢查卡":"PCB Pre-order Checklist","14 問 · 只回「沒問題」的打回":"14 questions · \u201clooks fine\u201d gets sent back","動手實驗室":"Hands-on Lab","ESP 工程課":"ESP Course","進課程 →":"Open the course →"," · 七篇 19 課 · ESP32 工程體系（獨立頁面）":" · 7 parts, 19 lessons · ESP32 engineering track (standalone page)"," · 20 個小實驗，改一個變量，看數字和 3D 一起變（獨立頁面）":" · 20 experiments — change one value, watch numbers and 3D move (standalone page)","進實驗室 →":"Open the lab →",
"AI 硬件創意流水線":"AI Hardware Pipeline",
"創意流水線":"Idea Pipeline",
"價格冊":"Price Book",
"創意庫":"Idea Library",
"外部項目":"External Projects",
"需求拆解":"Idea Breakdown",
"拆解需求":"Break Down",
"一句話快捷":"One-liner",
"步驟引導":"Guided Steps",
"粘貼鏈接做同款":"Clone from Link",
"我的 API Key":"My API Key",
"本地規則（默認）":"Local rules (default)",
"本地規則拆解":"Local-rule breakdown",
"網站 AI（預留）":"Site AI (reserved)",
"你的想法":"Your idea",
"示例：":"Examples:",
"陽台自動認鳥":"Balcony bird ID",
"桌面語音助手":"Desktop voice assistant",
"温濕度監測提醒":"Temp/humidity alerts",
"保存到本機":"Save locally",
"清除":"Clear",
"模型名":"Model name",
"AI 廠商":"AI provider",
"拆解方式":"Breakdown mode",
"五段工作流":"Five-stage workflow",
"創意":"Idea",
"仿真驗證":"Simulate",
"仿真":"Simulation",
"採購":"Buy",
"組裝":"Assemble",
"成品":"Finished",
"點子 + 方案與 BOM 草案":"Ideas + plan & BOM draft",
"iterx 產物與接線圖 · 採購閘門":"iterx artifacts & wiring · buying gate",
"價格冊核價 + BOM 合計":"Price check + BOM total",
"步驟 + 配圖 + 焊接注意":"Steps + photos + soldering notes",
"點亮驗收記錄":"Power-on acceptance log",
"描述想法，拆出實現方案":"Describe an idea, get a build plan",
"階段 1 · 創意":"Stage 1 · Idea",
"階段 2 · 仿真驗證":"Stage 2 · Simulate",
"階段 3 · 採購":"Stage 3 · Buy",
"階段 4 · 組裝":"Stage 4 · Assemble",
"階段 5 · 成品":"Stage 5 · Finished",
"整機項目示例（BOM 合計）":"Full builds (BOM totals)",
"沒有符合的零件，試試清除篩選或換個關鍵詞。":"No matching parts. Clear filters or try another keyword.",
"全部分組":"All groups",
"全部價格":"All prices",
"價格區間":"Price range",
"待核實":"Unverified",
"價格待核實":"Price unverified",
"公開參考價":"Public reference price",
"淘寶實核價":"Taobao verified price",
"亞馬遜價":"Amazon price",
"亞馬遜價待補":"Amazon price TBD",
"查看詳情":"Details",
"詳情":"Details",
"下一步":"Next",
"未開始":"Not started",
"未驗證":"Unverified",
"已完成":"Done",
"進行中":"In progress",
"查看原項目":"View original project",
"來源":"Source",
"許可證":"License",
"非商用":"Non-commercial",
"難度":"Difficulty",
"預算":"Budget",
"所用零件":"Parts used",
"BOM 拆解":"BOM breakdown",
"BOM 預估單":"BOM estimate",
"整機預估總價":"Estimated total",
"核心":"Core",
"輔料":"Supplies",
"可選":"Optional",
"複製 BOM 清單":"Copy BOM list",
"複製清單":"Copy list",
"已複製":"Copied",
"搜索零件":"Search parts",
"搜索":"Search",
"清除篩選":"Clear filters",
"排序":"Sort",
"價格從低到高":"Price: low to high",
"價格從高到低":"Price: high to low",
"默認排序":"Default sort",
"網格":"Grid",
"緊湊":"Compact",
"主題":"Theme",
"淺色":"Light",
"深色":"Dark",
"跟隨系統":"Auto",
"3D 查看":"3D view",
"3D 預覽":"3D preview",
"拖動旋轉 · 滾輪縮放":"Drag to rotate · scroll to zoom",
"翻面":"Flip",
"重置視角":"Reset view",
"關閉":"Close",
"返回":"Back",
"上一步":"Back",
"跳過":"Skip",
"完成":"Done",
"彙總確認":"Review",
"一鍵拆解":"Break it down",
"想做什麼":"What to build",
"用在哪":"Where it runs",
"感知什麼":"What it senses",
"執行/輸出什麼":"What it does/outputs",
"供電":"Power",
"聯網":"Connectivity",
"預算檔":"Budget tier",
"自由補充":"Add details",
"粘貼產品/項目鏈接":"Paste a product/project link",
"解析鏈接":"Parse link",
"做同款":"Clone this",
"與原款差異":"Differences from original",
"推薦平台":"Recommended platform",
"關鍵零件":"Key parts",
"功能需求":"Functional requirements",
"風險與替代":"Risks & alternatives",
"參數化外殼":"Parametric enclosure",
"外殼生成器":"Enclosure generator",
"導出 STL":"Export STL",
"導出 3MF":"Export 3MF",
"壁厚":"Wall thickness",
"間隙":"Clearance",
"內高":"Inner height",
"公差":"Tolerance",
"火花碰撞器":"Spark collider",
"隨機碰撞":"Random spark",
"存為點子":"Save as idea",
"跑仿真":"Run simulation",
"仿真狀態":"Simulation status",
"接線圖":"Wiring diagram",
"串口日誌":"Serial log",
"組裝步驟":"Assembly steps",
"焊接注意":"Soldering notes",
"驗收":"Acceptance",
"綜合分":"Score",
"便宜檔":"Budget tier",
"貴檔":"Premium tier",
"整機":"Full build",
"零件":"Parts",
"項目":"Projects",
"點子":"Ideas",
"合計":"Total",
"小計":"Subtotal",
"數量":"Qty",
"單價":"Unit price",
"名稱":"Name",
"分組":"Group",
"規格":"Specs",
"備註":"Notes",
"更新於":"Updated",
"核價日期":"Price checked",
"包郵":"Free shipping",
"多數包郵":"Mostly free shipping",
"部分包郵":"Some free shipping",
"折算":"converted",
"約":"approx. ",
"起":"from ",
"元":"CNY",
"以內":"or less",
"以上":"and up",
"全部":"All",
"其他":"Other",
"工具耗材":"Tools & consumables",
"製作耗材":"Making supplies",
"主控板":"Controller boards",
"傳感器與攝像頭":"Sensors & cameras",
"傳感與樹莓派配件":"Sensors & Pi accessories",
"視覺與音頻":"Vision & audio",
"無線與電源":"Wireless & power",
"基礎元件與驅動":"Components & drivers",
"線材與結構":"Cables & structure",
"家居與環境":"Home & environment",
"驅動執行":"Actuators",
"機械結構":"Mechanical",
"汽車電子":"Automotive",
"可穿戴":"Wearables",
"智能家居成品（參照）":"Smart-home products (reference)",
"開發板":"Dev board",
"傳感器":"Sensor",
"攝像頭":"Camera",
"顯示屏":"Display",
"電機":"Motor",
"舵機":"Servo",
"電池":"Battery",
"電源":"Power",
"無線":"Wireless",
"音頻":"Audio",
"顯示":"Display",
"傳感":"Sensing",
"主控":"Controller",
"模塊":"Module",
"模組":"Module",
"鏡頭":"Lens",
"桌面":"Desktop",
"陽台/户外":"Balcony / outdoor",
"家居":"Home",
"農業户外":"Agri / outdoor",
"可穿戴健康":"Wearable health",
"語音助手":"Voice assistant",
"視覺識別":"Vision",
"大模型對話":"LLM chat",
"本地大模型":"On-device LLM",
"智能家居":"Smart home",
"機器人":"Robotics",
"內容拍攝":"Content capture",
"多模態理解":"Multimodal",
"感知節點":"Sensing node",
"燈光":"Lighting",
"温濕度傳感器":"Temp/humidity sensor",
"麥克風模塊":"Microphone module",
"功放模塊":"Amp module",
"智能小車底盤套件":"Robot car chassis kit",
"小喇叭":"Small speaker",
"防水外殼/項目盒":"Waterproof enclosure / project box",
"杜邦線":"Dupont wires",
"麵包板":"Breadboard",
"樹莓派":"Raspberry Pi",
"樹莓派配件":"Pi accessories",
"開發套件":"Dev kit",
"主芯片":"Main chip",
"接口":"Interface",
"排針":"Pin header",
"本體":"Body",
"背面":"Back",
"正面":"Front",
"底座":"Base",
"探頭":"Probe",
"線纜本體":"Cable",
"輸出軸":"Output shaft",
"電機本體":"Motor body",
"機身":"Body",
"顯示面":"Display face",
"主器件 / 模塊本體":"Main device / module",
"接口 / 排針":"Interface / pins",
"接口 / 按鍵":"Interface / buttons",
"背面 / 底座":"Back / base",
"排針 / GPIO":"Pins / GPIO",
"尺寸為典型值估算":"Dimensions are typical-value estimates",
"3D 重建示意、非官方渲染":"3D reconstruction for illustration, not an official render",
"接口與針腳定義以官方文檔/接線圖為準。":"Pin definitions per official docs/wiring diagram.",
"背面焊點與絲印示意。":"Back solder joints & silkscreen illustration.",
"接口位置示意，以實物為準。":"Interface positions illustrative; check the real unit.",
"底座與銘牌示意。":"Base & label illustration.",
"合計只算已計價項，待核實項單獨標註，不編價。":"Totals count priced items only; unverified items are marked, never invented.",
"未仿真通過不進採購":"No buying before simulation passes",
"採購閘門":"Buying gate",
"立項與拆解":"Scope & breakdown",
"組裝焊接":"Assembly & soldering",
"成品驗收":"Final acceptance",
"已知件":"Known parts",
"通義千問（阿里雲百鍊）":"Qwen (Alibaba Cloud)",
"智譜 GLM":"Zhipu GLM",
"月之暗面 Kimi":"Moonshot Kimi",
"自定義 OpenAI 兼容端點":"Custom OpenAI-compatible endpoint",
"AI 廠商（主流 OpenAI 兼容接口都可接入）":"AI provider (mainstream OpenAI-compatible APIs)",
"粘貼你的 API Key（只存本機瀏覽器）":"Paste your API Key (stored only in this browser)",
"如：想做個陽台自動認鳥的 / 桌面語音助手 / 温濕度監測提醒":"e.g. balcony bird ID / desktop voice assistant / humidity alerts",
"安全説明：Key 只保存在你本機瀏覽器的 localStorage，拆解時由瀏覽器直連所選廠商 API，不上傳本站服務器；本站不寫死任何 Key。公共電腦請勿保存，用完點「清除」。未配置 Key 時默認本地規則拆解；AI 調用失敗會自動降級本地規則並明示。":"Security: your Key lives only in this browser's localStorage and calls the provider directly; it is never uploaded. Don't save on shared computers; clear after use. Without a Key, local rules are used; AI failures fall back to local rules with a notice.",
"網站 AI 為預留檔：默認未啓用。站長在服務器安全配置 Key 並設置同源中轉接口後啓用，前端不出現 Key；啓用前請用本地規則，或切到「我的 API Key」填自己的 Key。":"Site AI is reserved and off by default. Use local rules, or switch to My API Key and add your own."
};
/* 子串字典（零件名/標籤/長句中的詞組，長詞優先） */
var SUB=[
["智造港","FabHarbor"],["價格冊","price book"],["創意庫","idea library"],["外部項目","external projects"],
["公開參考價","public reference price"],["淘寶實核價","Taobao verified"],["淘寶參考價","Taobao reference"],
["亞馬遜","Amazon"],["待核實","unverified"],["未計入","excluded"],["不編價","no invented prices"],
["整機","full build"],["開發板","dev board"],["傳感器","sensor"],["攝像頭","camera"],["顯示屏","display"],
["温濕度","temp/humidity"],["麥克風","microphone"],["功放","amplifier"],["喇叭","speaker"],["舵機","servo"],
["電機","motor"],["電池","battery"],["充電","charging"],["電源","power"],["無線","wireless"],["藍牙","Bluetooth"],
["天線","antenna"],["模塊","module"],["模組","module"],["主控","controller"],["芯片","chip"],["鏡頭","lens"],
["外殼","enclosure"],["線材","cables"],["結構","structure"],["家居","home"],["環境","environment"],
["視覺","vision"],["音頻","audio"],["顯示","display"],["傳感","sensing"],["驅動","driver"],["執行","actuation"],
["機械","mechanical"],["汽車","automotive"],["可穿戴","wearable"],["機器人","robot"],["智能","smart"],
["語音","voice"],["識別","recognition"],["監測","monitoring"],["提醒","alerts"],["桌面","desktop"],
["陽台","balcony"],["户外","outdoor"],["農業","agri"],["健康","health"],["燈光","lighting"],["燈帶","LED strip"],
["繼電器","relay"],["開關","switch"],["按鍵","button"],["接口","interface"],["排針","pins"],["背面","back"],
["正面","front"],["本體","body"],["底座","base"],["探頭","probe"],["線纜","cable"],["杜邦線","Dupont wires"],
["麵包板","breadboard"],["樹莓派","Raspberry Pi"],["套件","kit"],["配件","accessories"],["工具","tools"],
["耗材","consumables"],["基礎元件","components"],["貴檔","premium"],["便宜","budget"],["仿真","simulation"],
["採購","buying"],["組裝","assembly"],["焊接","soldering"],["成品","finished"],["創意","idea"],["拆解","breakdown"],
["方案","plan"],["零件","parts"],["項目","project"],["點子","idea"],["價格","price"],["合計","total"],
["小計","subtotal"],["數量","qty"],["單價","unit price"],["來源","source"],["許可證","license"],
["非商用","non-commercial"],["難度","difficulty"],["預算","budget"],["詳情","details"],["下一步","next"],
["未開始","not started"],["未驗證","unverified"],["已完成","done"],["進行中","in progress"],["查看","view"],
["搜索","search"],["篩選","filter"],["排序","sort"],["分組","group"],["全部","all"],["其他","other"],
["包郵","free shipping"],["折算","converted"],["尺寸","dimensions"],["估算","estimate"],["示意","illustration"],
["官方","official"],["文檔","docs"],["接線圖","wiring diagram"],["規格","specs"],["為準","prevails"],
["核心","core"],["輔料","supplies"],["可選","optional"],["複製","copy"],["清單","list"],["關閉","close"],
["返回","back"],["跳過","skip"],["完成","done"],["清除","clear"],["保存","save"],["本地","local"],
["規則","rules"],["默認","default"],["自定義","custom"],["廠商","provider"],["模型","model"],
["階段","stage"],["流程","workflow"],["驗證","validation"],["閘門","gate"],["驗收","acceptance"],
["立項","scoping"],["已知件","known parts"],["寸","-inch "],["約","approx. "],["起","from "],
["檢索",""],["價待補"," price TBD"],["匯率","FX rate"],["當前","current"],["零售","retail"],["批發","wholesale"],["兩檔","two tiers"],["區間","range"],["預估","estimate"],["高位","high end"],["帶日期","dated"],["五段","five-stage"],["待建","to build"],["微雪","Waveshare"],["參照價","reference price"],["四核","quad-core"],["合規","compliance"],["離線","offline"],["墨水屏","e-ink"],["眼鏡","glasses"],["相機","camera"],["計價","priced"],["另有","plus"],["常見","common"],["通用","general"],["供電","power supply"],["連接","connectivity"],["定位","positioning"],["儀器","instruments"],["通信","comms"],["內存","memory"],["漲價","price hike"],["舊價","old price"],["過期","expired"],["口徑","basis"],["單買","single-unit"],["含","incl. "],["請按","use"],["至","to"],["後","after"],["前","before"],["與"," & "],["及"," & "],["或"," or "],["的",""],["了",""],["是"," is "],["在"," in "],["為"," as "],["可","can "],["能","can "],["用","use "],["做","build "],["看","view "],["聽","listen "],["説","speak "],["大","large"],["小","small"],["新","new"],["高","high"],["低","low"],["長","long"],["短","short"],["全","full"],["雙","dual"],["單","single"],["多","multi"],["微","micro"],["超","ultra"],["帶","with "],["無","no "],["有","with "],["型"," type"],["版"," edition"],["款"," model"],["類"," class"],["系"," series"],["級","-grade"],["核","-core"],["路","-channel"],["口"," port"],["針","-pin"],["線"," cable"],["板"," board"],["屏"," display"],["燈"," light"],["聲"," audio"],["圖"," image"],["文"," text"],["字"," character"],["手"," hand"],["腳"," foot"],["頭"," head"],["身"," body"],["水"," water"],["氣"," air"],["電"," electric"],["熱"," thermal"],["光"," light"],["磁"," magnetic"],["力"," force"],["速"," speed"],["重"," weight"],["温"," temp"],["濕"," humidity"],["壓"," pressure"],["流"," current"],["阻"," resistance"],["容"," capacitance"],["感"," sensing"],["測"," measure"],["檢"," detect"],["控"," control"],["調"," adjust"],["轉"," rotate"],["移"," move"],["開"," open"],["關"," close"],["啓"," start"],["停"," stop"],["進"," enter"],["出"," out"],["入"," in"],["上"," up"],["下"," down"],["左"," left"],["右"," right"],["中"," mid"],["外",""],["內",""],["間"," between"],["時"," time"],["日"," day"],["月"," month"],["年"," year"],["分"," min"],["秒"," sec"],["次"," times"],["每"," per "],["各"," each "],["此"," this "],["該"," the "],["其"," its "],["它"," it "],["我"," I "],["你"," you "],["他"," he "],["們",""],["這"," this "],["那"," that "],["哪"," which "],["什麼"," what "],["怎麼"," how "],["為什麼"," why "],["可以","can "],["需要","needs "],["應該","should "],["已經","already "],["正在",""],["將","will "],["會","will "],["要","want "],["想","want "],["讓","let "],["給","give "],["把",""],["被",""],["從"," from "],["到"," to "],["對"," for "],["於"," at "],["以"," by "],["而"," and "],["但"," but "],["如果"," if "],["因為"," because "],["所以"," so "],["然後"," then "],["再"," again "],["也"," also "],["都"," all "],["只"," only "],["就"," "],["還"," still "],["更"," more "],["最"," most "],["很"," very "],["太"," too "],["真"," real "],["假"," fake "],["好"," good"],["壞"," bad"],["快"," fast"],["慢"," slow"],["早"," early"],["晚"," late"],["先"," first "],["最後"," finally "],["開始","start"],["結束","end"],["繼續","continue"],["完成","complete"],["成功","success"],["失敗","fail"],["錯誤","error"],["問題","issue"],["注意","note"],["提示","tip"],["説明","notes"],["介紹","intro"],["使用","use"],["安裝","install"],["配置","config"],["設置","settings"],["管理","manage"],["支持","supports"],["兼容","compatible"],["適用","for"],["適合","fits"],["推薦","recommended"],["選擇","choose"],["點擊","click"],["打開","open"],["關閉","close"],["查看","view"],["顯示","show"],["隱藏","hide"],["添加","add"],["刪除","delete"],["修改","edit"],["更新","update"],["下載","download"],["上傳","upload"],["發送","send"],["接收","receive"],["讀取","read"],["寫入","write"],["保存","save"],["加載","load"],["運行","run"],["測試","test"],["驗證","verify"],["檢查","check"],["確認","confirm"],["取消","cancel"],["確定","OK"],["返回","back"],["前進","forward"],["刷新","refresh"],["重試","retry"],["硬件","hardware"],["平台","platform"],["參考","reference"],["國產","domestic"],["保護","protection"],["樂鑫","Espressif"],["認鳥","bird ID"],["立創","LCSC"],["香橙派","Orange Pi"],["雲端","cloud"],["第三方","third-party"],["模擬","analog"],["主機","host"],["觸摸","touch"],["套裝","set"],["品牌","brand"],["計算","compute"],["形態","form factor"],["診斷","diagnostics"],["巢箱","nest box"],["錄音","recording"],["自動","auto"],["千兆","gigabit"],["表情","emoji"],["寵物","pet"],["土壤","soil"],["淘寶","Taobao"],["替代","alternative"],["指導","guide"],["僅供學習","for learning only"],["非醫療器械","not a medical device"],["金屬齒","metal gear"],["檔取",""],["制動","braking"],["轉向","steering"],["營運車","commercial vehicle"],["部標","ministry-standard"],["私改","modify"],["電路","circuit"],["只讀","read-only"],["優先","preferred"],["影響","affect"],["元"," CNY"],["以內"," or less"],["以上"," and up"],["個",""],["項"," items"],["條",""],["種"," types"]
,
["价格册", "price book"],
["创意库", "idea library"],
["外部项目", "external projects"],
["公开参考价", "public reference price"],
["淘宝实核价", "Taobao verified"],
["淘宝参考价", "Taobao reference"],
["亚马逊", "Amazon"],
["待核实", "unverified"],
["未计入", "excluded"],
["不编价", "no invented prices"],
["整机", "full build"],
["开发板", "dev board"],
["传感器", "sensor"],
["摄像头", "camera"],
["显示屏", "display"],
["温湿度", "temp/humidity"],
["麦克风", "microphone"],
["舵机", "servo"],
["电机", "motor"],
["电池", "battery"],
["充电", "charging"],
["电源", "power"],
["无线", "wireless"],
["蓝牙", "Bluetooth"],
["天线", "antenna"],
["模块", "module"],
["模组", "module"],
["镜头", "lens"],
["外壳", "enclosure"],
["线材", "cables"],
["结构", "structure"],
["环境", "environment"],
["视觉", "vision"],
["音频", "audio"],
["显示", "display"],
["传感", "sensing"],
["驱动", "driver"],
["执行", "actuation"],
["机械", "mechanical"],
["汽车", "automotive"],
["机器人", "robot"],
["语音", "voice"],
["识别", "recognition"],
["监测", "monitoring"],
["阳台", "balcony"],
["农业", "agri"],
["灯光", "lighting"],
["灯带", "LED strip"],
["继电器", "relay"],
["开关", "switch"],
["按键", "button"],
["排针", "pins"],
["本体", "body"],
["探头", "probe"],
["线缆", "cable"],
["杜邦线", "Dupont wires"],
["面包板", "breadboard"],
["树莓派", "Raspberry Pi"],
["基础元件", "components"],
["贵档", "premium"],
["采购", "buying"],
["组装", "assembly"],
["创意", "idea"],
["项目", "project"],
["点子", "idea"],
["价格", "price"],
["合计", "total"],
["小计", "subtotal"],
["数量", "qty"],
["单价", "unit price"],
["来源", "source"],
["许可证", "license"],
["难度", "difficulty"],
["预算", "budget"],
["详情", "details"],
["未开始", "not started"],
["未验证", "unverified"],
["进行中", "in progress"],
["筛选", "filter"],
["分组", "group"],
["包邮", "free shipping"],
["文档", "docs"],
["接线图", "wiring diagram"],
["规格", "specs"],
["为准", "prevails"],
["辅料", "supplies"],
["可选", "optional"],
["复制", "copy"],
["清单", "list"],
["关闭", "close"],
["跳过", "skip"],
["规则", "rules"],
["默认", "default"],
["自定义", "custom"],
["厂商", "provider"],
["阶段", "stage"],
["验证", "validation"],
["闸门", "gate"],
["验收", "acceptance"],
["立项", "scoping"],
["约", "approx. "],
["检索", ""],
["价待补", " price TBD"],
["汇率", "FX rate"],
["当前", "current"],
["批发", "wholesale"],
["两档", "two tiers"],
["区间", "range"],
["预估", "estimate"],
["带日期", "dated"],
["参照价", "reference price"],
["合规", "compliance"],
["离线", "offline"],
["眼镜", "glasses"],
["相机", "camera"],
["计价", "priced"],
["常见", "common"],
["供电", "power supply"],
["连接", "connectivity"],
["仪器", "instruments"],
["内存", "memory"],
["涨价", "price hike"],
["旧价", "old price"],
["过期", "expired"],
["口径", "basis"],
["单买", "single-unit"],
["请按", "use"],
["后", "after"],
["与", " & "],
["为", " as "],
["听", "listen "],
["说", "speak "],
["长", "long"],
["双", "dual"],
["单", "single"],
["带", "with "],
["无", "no "],
["类", " class"],
["级", "-grade"],
["针", "-pin"],
["线", " cable"],
["灯", " light"],
["声", " audio"],
["图", " image"],
["脚", " foot"],
["头", " head"],
["气", " air"],
["电", " electric"],
["热", " thermal"],
["湿", " humidity"],
["压", " pressure"],
["测", " measure"],
["检", " detect"],
["调", " adjust"],
["转", " rotate"],
["开", " open"],
["关", " close"],
["启", " start"],
["进", " enter"],
["内", ""],
["间", " between"],
["时", " time"],
["该", " the "],
["们", ""],
["这", " this "],
["什么", " what "],
["怎么", " how "],
["为什么", " why "],
["应该", "should "],
["已经", "already "],
["将", "will "],
["会", "will "],
["让", "let "],
["给", "give "],
["从", " from "],
["对", " for "],
["于", " at "],
["因为", " because "],
["然后", " then "],
["还", " still "],
["坏", " bad"],
["最后", " finally "],
["开始", "start"],
["结束", "end"],
["继续", "continue"],
["失败", "fail"],
["错误", "error"],
["问题", "issue"],
["说明", "notes"],
["介绍", "intro"],
["安装", "install"],
["设置", "settings"],
["适用", "for"],
["适合", "fits"],
["推荐", "recommended"],
["选择", "choose"],
["点击", "click"],
["打开", "open"],
["关闭", "close"],
["显示", "show"],
["隐藏", "hide"],
["删除", "delete"],
["下载", "download"],
["上传", "upload"],
["发送", "send"],
["读取", "read"],
["写入", "write"],
["加载", "load"],
["运行", "run"],
["测试", "test"],
["验证", "verify"],
["检查", "check"],
["确认", "confirm"],
["确定", "OK"],
["前进", "forward"],
["重试", "retry"],
["参考", "reference"],
["国产", "domestic"],
["保护", "protection"],
["乐鑫", "Espressif"],
["认鸟", "bird ID"],
["立创", "LCSC"],
["云端", "cloud"],
["模拟", "analog"],
["主机", "host"],
["触摸", "touch"],
["套装", "set"],
["计算", "compute"],
["形态", "form factor"],
["诊断", "diagnostics"],
["录音", "recording"],
["自动", "auto"],
["宠物", "pet"],
["淘宝", "Taobao"],
["指导", "guide"],
["仅供学习", "for learning only"],
["非医疗器械", "not a medical device"],
["金属齿", "metal gear"],
["档取", ""],
["制动", "braking"],
["转向", "steering"],
["营运车", "commercial vehicle"],
["部标", "ministry-standard"],
["电路", "circuit"],
["只读", "read-only"],
["优先", "preferred"],
["影响", "affect"],
["以内", " or less"],
["个", ""],
["项", " items"],
["条", ""],
["种", " types"]
];
SUB.sort(function(a,b){return b[0].length-a[0].length;});
var RATE=7.2;
function convertPrices(s){
  return s.replace(/¥\s*([\d,]+(?:\.\d+)?)(?:\s*[–—-]\s*([\d,]+(?:\.\d+)?))?/g,function(m,a,b){
    var fa=parseFloat(a.replace(/,/g,"")),fb=b?parseFloat(b.replace(/,/g,"")):null;
    if(!isFinite(fa))return m;
    var usd=fb?("$"+(fa/RATE).toFixed(fa/RATE<10?2:0)+"–$"+(fb/RATE).toFixed(fb/RATE<10?2:0)):("$"+(fa/RATE).toFixed(fa/RATE<10?2:0));
    return m+" (≈"+usd+")";
  });
}

/* 日/韓：敍事 Hero + UI 骨架（頂欄/雙Tab/工具欄/五段）；零件備註等數據文本保留中文，頁面有標註 */
var JA={
/* 宣傳圖文字層（底圖無字，文字走字典） */
"做硬件應該像做軟件一樣簡單":"ハードウェア作りは、ソフトウェア作りと同じくらい簡単に",
"項元器件 · 全部 3D":"部品 · すべて3D",
"項 Amazon 美元價已核":"Amazon価格を確認済み",
"五段":"5段階",
"創意到成品流水線":"アイデアから完成品まで",
"一句話拆解創意 → 方案 + BOM 預估單":"一文で伝える → 方案 + BOM見積もり",
"高精度 3D · FabHarbor 3D 展示":"高精度3D · FabHarbor 3Dショーケース",
"ESP32-S3 開發板  ¥10.4–18":"ESP32-S3 開発ボード  ¥10.4–18",
"仿真":"検証",
"FabHarbor · 智造港":"FabHarbor","智造港":"智造港",
"由一粒元器件，":"一粒の部品から、","到一座智慧工廠。":"スマート工場へ。","收起":"閉じる","展開":"開く",
"先算錢，再下單":"まず計算、それから註文","拆一個想法看看 →":"アイデアを分解してみる →",
"我們相信，做硬件應該像做軟件一樣簡單。今天，AI 能陪一個想法，走完從靈感到成品的路。":"私たちは信じています。ハードウェア作りは、ソフトウェア作りと同じくらい簡単であるべきだと。今、AIはアイデアをひらめきから完成品まで連れて行けます。","以前做硬件，要查價格、選芯片、畫板子，錯一步就白花錢，想法大多停在想法。現在 AI 能拆需求、挑零件、算總價，買之前先跑仿真。剩下的，就是動手組裝。":"以前は部品の価格調べ、チップ選び、基板設計が必要で、一つ間違えればお金が無駄になり、アイデアの多くはそこで止まった。今はAIが要件を分解し、部品を選び、総額を計算し、買う前にシミュレーションまでできる。あとは自分の手で組み立てるだけ。",
"項零件，都有圖和 3D":"點の部品、全部寫真＆3D","項，價格我查到了":"點、価格を調べた",
"我攢的點子 + 別人的項目":"私のアイデア＋他人のプロジェクト","5 段":"5段階",
"從想法到做完":"アイデアから完成まで",
"1215+ 項零件帶圖帶價 · 整機 BOM · 零件 3D":"部品1215點以上（寫真・価格）· 本體BOM · 部品3D",
"創意 → 仿真 → 採購 → 組裝 → 成品":"アイデア → 検証 → 購入 → 組立 → 完成","主視圖切換":"メイン表示切替",
"BOM 價格冊":"BOM価格表","PCB 下單前檢查卡":"PCB発注前チェックカード","14 問 · 只回「沒問題」的打回":"14問 · 「問題なし」は差し戻し","動手實驗室":"ハンズオンラボ","ESP 工程課":"ESPコース","進課程 →":"コースへ →"," · 七篇 19 課 · ESP32 工程體系（獨立頁面）":" · 全7編19課 · ESP32 工学コース（独立ページ）"," · 20 個小實驗，改一個變量，看數字和 3D 一起變（獨立頁面）":" · 実験20件、値を変えて數字と3Dを確認（獨立ページ）","進實驗室 →":"ラボへ →","AI 硬件創意流水線":"AIハードウェア・パイプライン","創意流水線":"アイデア・パイプライン",
"價格冊":"価格表","創意庫":"アイデア集","外部項目":"外部プロジェクト","需求拆解":"要件分解","拆解需求":"分解する",
"整機 BOM":"本體BOM","DIY 項目":"DIYプロジェクト","買前驗證":"購入前検証","一鍵部署 ▾":"ワンクリック配備 ▾",
"主題切換":"テーマ切替","頁面導航":"ページナビ","淺色":"ライト","深色":"ダーク","跟隨系統":"自動",
"階段 1 · 創意":"段階1 · アイデア","階段 2 · 仿真驗證":"段階2 · 検証","階段 3 · 採購":"段階3 · 購入",
"階段 4 · 組裝":"段階4 · 組立","階段 5 · 成品":"段階5 · 完成","五段工作流":"5段階ワークフロー",
"創意":"アイデア","仿真驗證":"検証","採購":"購入","組裝":"組立","成品":"完成",
"點子 + 方案與 BOM 草案":"アイデア＋計畫とBOM案","iterx 產物與接線圖 · 採購閘門":"iterx成果物と配線図 · 購入ゲート",
"價格冊核價 + BOM 合計":"価格確認＋BOM合計","步驟 + 配圖 + 焊接注意":"手順＋寫真＋はんだ注意","點亮驗收記錄":"通電検収記録",
"描述想法，拆出實現方案":"アイデアを語れば、実現計畫に分解","你的想法":"あなたのアイデア",
"本地規則（默認）":"ローカルルール（既定）","我的 API Key":"自分のAPIキー","網站 AI（預留）":"サイトAI（予約）",
"拆解方式":"分解方式","示例：":"例：","陽台自動認鳥":"バルコニー鳥認識","桌面語音助手":"卓上音聲アシスタント",
"温濕度監測提醒":"温濕度アラート","零件篩選":"部品フィルター","價格區間":"価格帯","分組":"グループ",
"價格狀態":"価格狀態","只看淘寶實核":"淘寶実核のみ","只看有價":"価格ありのみ","清除全部篩選":"フィルター全解除",
"搜索零件：ESP32 / 麥克風 / 舵機 / 杜邦線…":"部品検索：ESP32 / マイク / サーボ / ジャンパ線…","搜索零件":"部品検索",
"清除搜索":"検索クリア","排序方式":"並び順","默認排序":"既定順","價格低 → 高":"価格 安→高","價格高 → 低":"価格 高→安",
"按名稱":"名前順","視圖切換":"表示切替","網格":"グリッド","列表":"リスト",
"整機項目示例（BOM 合計）":"本體プロジェクト例（BOM合計）","回到頂部":"トップへ戻る","關閉":"閉じる",
"重置篩選":"フィルターをリセット","篩選":"フィルター","一鍵拆解":"ワンクリック分解","下一步":"次へ","上一步":"戻る",
"完成":"完了","跳過":"スキップ","保存到本機":"ローカル保存","清除":"クリア","模型名":"モデル名","AI 廠商":"AIプロバイダ"
};
var KO={
/* 宣傳圖文字層（底圖無字，文字走字典） */
"做硬件應該像做軟件一樣簡單":"하드웨어 만들기는 소프트웨어 만들기만큼 쉬워야 합니다",
"項元器件 · 全部 3D":"부품 · 전부 3D",
"項 Amazon 美元價已核":"Amazon 가격 확인 완료",
"五段":"5단계",
"創意到成品流水線":"아이디어에서 완성품까지",
"一句話拆解創意 → 方案 + BOM 預估單":"한 문장으로 설명 → 계획 + BOM 견적",
"高精度 3D · FabHarbor 3D 展示":"고정밀 3D · FabHarbor 3D 쇼케이스",
"ESP32-S3 開發板  ¥10.4–18":"ESP32-S3 개발보드  ¥10.4–18",
"仿真":"검증",
"FabHarbor · 智造港":"FabHarbor","智造港":"智造港",
"由一粒元器件，":"한 개의 부품에서 ","到一座智慧工廠。":"스마트 공장까지.","收起":"접기","展開":"펼치기",
"先算錢，再下單":"먼저 계산, 그다음 주문","拆一個想法看看 →":"아이디어 하나 분해해 보기 →",
"我們相信，做硬件應該像做軟件一樣簡單。今天，AI 能陪一個想法，走完從靈感到成品的路。":"우리는 믿습니다. 하드웨어 만들기는 소프트웨어 만들기만큼 쉬워야 합니다. 오늘날 AI는 아이디어를 영감에서 완성품까지 데려갈 수 있습니다.","以前做硬件，要查價格、選芯片、畫板子，錯一步就白花錢，想法大多停在想法。現在 AI 能拆需求、挑零件、算總價，買之前先跑仿真。剩下的，就是動手組裝。":"예전에는 부품 가격을 찾고, 칩을 고르고, 보드를 설계해야 했고, 한 번 틀리면 돈이 날아갔습니다. 아이디어 대부분은 거기서 멈췄습니다. 지금은 AI가 요구사항을 나누고, 부품을 고르고, 총비용을 계산하고, 사기 전에 시뮬레이션까지 돌려 줍니다. 남은 건 직접 조립하는 일뿐입니다.",
"項零件，都有圖和 3D":"개 부품, 모두 사진＆3D","項，價格我查到了":"개, 가격을 찾아냈다",
"我攢的點子 + 別人的項目":"내 아이디어＋남의 프로젝트","5 段":"5단계",
"從想法到做完":"아이디어부터 완성까지",
"1215+ 項零件帶圖帶價 · 整機 BOM · 零件 3D":"부품 1215개 이상(사진·가격) · 본체 BOM · 부품 3D",
"創意 → 仿真 → 採購 → 組裝 → 成品":"아이디어 → 검증 → 구매 → 조립 → 완성","主視圖切換":"메인 화면 전환",
"BOM 價格冊":"BOM 가격표","PCB 下單前檢查卡":"PCB 주문 전 체크카드","14 問 · 只回「沒問題」的打回":"14문항 · \u201c문제없음\u201d은 반려","動手實驗室":"핸즈온 랩","ESP 工程課":"ESP 강좌","進課程 →":"과정 보기 →"," · 七篇 19 課 · ESP32 工程體系（獨立頁面）":" · 7편 19강 · ESP32 공학 과정(독립 페이지)"," · 20 個小實驗，改一個變量，看數字和 3D 一起變（獨立頁面）":" · 실험 20개, 값 하나 바꾸면 숫자와 3D가 함께 (독립 페이지)","進實驗室 →":"랩으로 →","AI 硬件創意流水線":"AI 하드웨어 파이프라인","創意流水線":"아이디어 파이프라인",
"價格冊":"가격표","創意庫":"아이디어 모음","外部項目":"외부 프로젝트","需求拆解":"요구 분해","拆解需求":"분해하기",
"整機 BOM":"본체 BOM","DIY 項目":"DIY 프로젝트","買前驗證":"구매 전 검증","一鍵部署 ▾":"원클릭 배포 ▾",
"主題切換":"테마 전환","頁面導航":"페이지 탐색","淺色":"라이트","深色":"다크","跟隨系統":"자동",
"階段 1 · 創意":"단계 1 · 아이디어","階段 2 · 仿真驗證":"단계 2 · 검증","階段 3 · 採購":"단계 3 · 구매",
"階段 4 · 組裝":"단계 4 · 조립","階段 5 · 成品":"단계 5 · 완성","五段工作流":"5단계 워크플로",
"創意":"아이디어","仿真驗證":"검증","採購":"구매","組裝":"조립","成品":"완성",
"點子 + 方案與 BOM 草案":"아이디어＋계획과 BOM 초안","iterx 產物與接線圖 · 採購閘門":"iterx 산출물과 배선도 · 구매 게이트",
"價格冊核價 + BOM 合計":"가격 확인＋BOM 합계","步驟 + 配圖 + 焊接注意":"단계＋사진＋납땜 주의","點亮驗收記錄":"전원 검수 기록",
"描述想法，拆出實現方案":"아이디어를 말하면 실현 계획으로 분해","你的想法":"당신의 아이디어",
"本地規則（默認）":"로컬 규칙(기본)","我的 API Key":"내 API 키","網站 AI（預留）":"사이트 AI(예약)",
"拆解方式":"분해 방식","示例：":"예:","陽台自動認鳥":"발코니 새 인식","桌面語音助手":"탁상 음성 비서",
"温濕度監測提醒":"온습도 알림","零件篩選":"부품 필터","價格區間":"가격대","分組":"그룹",
"價格狀態":"가격 상태","只看淘寶實核":"타오바오 실측만","只看有價":"가격 있는 것만","清除全部篩選":"필터 모두 지우기",
"搜索零件：ESP32 / 麥克風 / 舵機 / 杜邦線…":"부품 검색: ESP32 / 마이크 / 서보 / 점퍼선…","搜索零件":"부품 검색",
"清除搜索":"검색 지우기","排序方式":"정렬 방식","默認排序":"기본 정렬","價格低 → 高":"가격 낮→높","價格高 → 低":"가격 높→낮",
"按名稱":"이름순","視圖切換":"보기 전환","網格":"그리드","列表":"목록",
"整機項目示例（BOM 合計）":"본체 프로젝트 예시(BOM 합계)","回到頂部":"맨 위로","關閉":"닫기",
"重置篩選":"필터 초기화","篩選":"필터","一鍵拆解":"원클릭 분해","下一步":"다음","上一步":"이전",
"完成":"완료","跳過":"건너뛰기","保存到本機":"로컬 저장","清除":"지우기","模型名":"모델명","AI 廠商":"AI 제공자"
};
var TOGGLE={zh:["收起","展開"],en:["Collapse","Expand"],ja:["閉じる","開く"],ko:["접기","펼치기"]};
var LANGNOTE={en:"EN: UI is translated; some part notes remain in Chinese (not fully translated yet).",
ja:"日本語：UI骨格とヒーローは翻訳済み。部品メモ等のデータ本文は中國語のままです（未翻訳）。",
ko:"한국어: UI 골격과 히어로는 번역됨. 부품 메모 등 데이터 본문은 중국어로 남아 있습니다(미번역)."};
function translate(s){
  if(!s||!/[\u4e00-\u9fff]/.test(s))return s;
  var t=s.trim();
  if(lang==="ja"||lang==="ko"){
    var D=lang==="ja"?JA:KO;
    if(D[t])return s.replace(t,D[t]);
    return s.replace(/(\d+)\s*項沒查到，標了待核實，沒編。核心\s*(\d+)\s*項又查了亞馬遜美元價，查到\s*(\d+)\s*項。/,
      lang==="ja"?"$1點は見つからず「未確認」と明記、捏造なし。中核$2點のうち$3點はAmazon米ドル価格も調べた。"
                 :"$1개는 못 찾아 '미확인'으로 표시, 지어내지 않았다. 핵심 $2개 중 $3개는 Amazon 달러 가격도 확인했다.")
      .replace("桌面 AI 助手整機預估 ¥74.38 起。拆想法：一句話、7 步問答、粘鏈接。想用 AI 拆，填自己的 Key，只存在你瀏覽器裏。整套開源，MIT。",
      lang==="ja"?"卓上AIアシスタントの本體見積は¥74.38から。分解は3通り：一文、7ステップの質問、リンク貼付け。AIに任せたいなら自分のキーを、ブラウザ內だけに殘る。全部オープンソース、MIT。"
                 :"탁상 AI 비서 본체 견적은 ¥74.38부터. 분해는 세 가지: 한 문장, 7단계 질문, 링크 붙여넣기. AI로 하고 싶으면 내 키를, 브라우저에만 남는다. 전부 오픈소스, MIT.");
  }
  if(EXACT[t])return s.replace(t,EXACT[t]);
  var out=s;
  out=out.replace(/(\d+)\s*項沒查到，標了待核實，沒編。核心\s*(\d+)\s*項又查了亞馬遜美元價，查到\s*(\d+)\s*項。/,
    "$1 prices I couldn't find are marked unverified — not invented. Of the core $2 parts, $3 also have Amazon USD prices. ")
    .replace("桌面 AI 助手整機預估 ¥74.38 起。拆想法：一句話、7 步問答、粘鏈接。想用 AI 拆，填自己的 Key，只存在你瀏覽器裏。整套開源，MIT。",
    "The desktop AI assistant build estimates from ¥74.38. Break down an idea three ways: one sentence, a 7-step Q&A, or paste a link. Want AI to do it? Bring your own key — it stays in your browser. Fully open source, MIT.");
  for(var i=0;i<SUB.length;i++){out=out.split(SUB[i][0]).join(SUB[i][1]);}
  out=convertPrices(out);
  return out;
}
var origText=new WeakMap(),origAttr=new WeakMap();
function applyNode(root){
  var walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT,{acceptNode:function(n){
    var p=n.parentNode;if(!p)return NodeFilter.FILTER_REJECT;
    var tag=p.nodeName;if(tag==="SCRIPT"||tag==="STYLE"||tag==="TEXTAREA")return NodeFilter.FILTER_REJECT;
    if((tag==="OPTION"||tag==="SELECT")&&p.closest&&p.closest("#ohbLangBtn"))return NodeFilter.FILTER_REJECT;
    return NodeFilter.FILTER_ACCEPT;}});
  var nodes=[],n;while(n=walker.nextNode())nodes.push(n);
  nodes.forEach(function(node){
    if(!origText.has(node))origText.set(node,node.nodeValue);
    var o=origText.get(node);
    var v=lang!=="zh"?translate(o):o;
    if(node.nodeValue!==v)node.nodeValue=v;
  });
  var els=root.querySelectorAll?root.querySelectorAll("[placeholder],[title],[aria-label],[alt]"):[];
  els.forEach(function(el){
    ["placeholder","title","aria-label","alt"].forEach(function(a){
      if(!el.hasAttribute(a))return;
      var store=origAttr.get(el);if(!store){store={};origAttr.set(el,store);}
      if(!(a in store))store[a]=el.getAttribute(a);
      var v=lang!=="zh"?translate(store[a]):store[a];
      if(el.getAttribute(a)!==v)el.setAttribute(a,v);
    });
  });
}
var applying=false;
function applyAll(){
  if(applying)return;applying=true;
  try{
    document.documentElement.lang=lang==="zh"?"zh-HK":lang;
    if(!document.__ohbTitle)document.__ohbTitle=document.title;
    document.title=lang!=="zh"?translate(document.__ohbTitle):document.__ohbTitle;
    applyNode(document.body);
  var cov=document.getElementById("ohbCoverImg");
  if(cov){/* 品牌主視覺：四語共用同一張原創 SVG */
    cov.alt={zh:"FabHarbor · 智造港：由一粒元器件，到一座智慧工廠",en:"FabHarbor: from a single component to a smart factory",ja:"FabHarbor · 智造港：一粒の部品からスマート工場へ",ko:"FabHarbor · 智造港: 한 개의 부품에서 스마트 공장까지"}[lang];}
    var nt=document.getElementById("narrativeToggle"),nv=document.getElementById("narrative");
    if(nt&&nv)nt.textContent=TOGGLE[lang][nv.classList.contains("collapsed")?1:0];
    var ln=document.querySelector(".en-note");if(ln&&LANGNOTE[lang])ln.textContent=LANGNOTE[lang];
    var btn=document.getElementById("ohbLangBtn");
    if(btn)btn.value=lang;
  }finally{applying=false;}
}
function setLang(l){
  lang=["zh","en","ja","ko"].indexOf(l)>=0?l:"zh";
  try{localStorage.setItem(KEY,lang);}catch(e){}
  var rm=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
  if(rm){applyAll();}
  else{
    document.body.style.transition="opacity 90ms ease";
    document.body.style.opacity=".35";
    setTimeout(function(){applyAll();document.body.style.opacity="";
      setTimeout(function(){document.body.style.transition="";},100);},90);
  }
  setTimeout(function(){if(window.__ohbMovePill)window.__ohbMovePill();},220);
}
function init(){
  var bar=document.querySelector(".topbar-in")||document.querySelector("header")||document.body;
  var btn=document.createElement("select");
  btn.id="ohbLangBtn";
  btn.setAttribute("aria-label","Switch language / 切換語言 / 言語切替 / 언어 전환");
  [["zh","中文"],["en","English"],["ja","日本語"],["ko","한국어"]].forEach(function(o){
    var op=document.createElement("option");op.value=o[0];op.textContent=o[1];btn.appendChild(op);});
  btn.value=lang;
  btn.addEventListener("change",function(){setLang(btn.value);});
  bar.appendChild(btn);
  applyAll();
  var mo=new MutationObserver(function(muts){
    if(lang==="zh"||applying)return;
    applying=true;
    try{muts.forEach(function(m){
      m.addedNodes&&m.addedNodes.forEach(function(node){
        if(node.nodeType===1)applyNode(node);
        else if(node.nodeType===3&&node.parentNode)applyNode(node.parentNode);
      });
    });}finally{applying=false;}
  });
  mo.observe(document.body,{childList:true,subtree:true});
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",init);else init();
window.__ohbSetLang=setLang;
})();
</script>

<!-- IFLOAD:START loading組合 首屏A零件拼裝+列表C骨架屏+長任務B流程光點 -->
<style>
.ifload-splash{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:linear-gradient(140deg,#eaf7f3,#f7fbf9 55%,#fdf3e3);transition:opacity .12s;cursor:pointer}
.ifload-splash.out{opacity:0}
.ifload-box{text-align:center;font-family:system-ui,sans-serif;color:#102a2e}
.ifload-stage{position:relative;width:280px;height:210px;margin:0 auto;border:3px dashed rgba(14,159,143,.45);border-radius:28px;background:rgba(255,255,255,.55)}
.ifload-part{position:absolute;padding:9px 13px;border-radius:12px;background:#fff;border:2px solid #d2e2de;box-shadow:0 8px 22px rgba(16,42,46,.14);font-size:13px;font-weight:700;opacity:0;transform:translateY(26px) scale(.85);transition:all .45s cubic-bezier(.2,.9,.25,1.25)}
.ifload-part.in{opacity:1;transform:none}
.ifload-pct{font-size:15px;font-weight:800;color:#0e786e;margin-top:14px}
.ifload-brand{font-size:21px;font-weight:800;margin-top:4px}
.ifload-slogan{font-size:13px;color:#5b7672;margin-top:2px}
.ifload-skel{position:absolute;inset:0;z-index:5;display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:14px;padding:14px;background:var(--bg,#f4faf8);align-content:start;overflow:hidden}
.ifload-sk{height:150px;border-radius:18px;background:linear-gradient(100deg,#e2edea 40%,#fff 50%,#e2edea 60%);background-size:200% 100%;animation:ifload-sh 1.2s infinite}
@keyframes ifload-sh{to{background-position:-200% 0}}
.ifload-flow{position:fixed;left:50%;bottom:26px;transform:translateX(-50%);z-index:9998;background:rgba(255,255,255,.94);border:1px solid #d2e2de;border-radius:20px;box-shadow:0 16px 44px rgba(16,42,46,.2);padding:16px 22px 12px;font-family:system-ui,sans-serif;color:#102a2e;min-width:min(440px,92vw)}
.ifload-track{position:relative;height:8px;background:#cde0da;border-radius:99px;margin:14px 14px 8px}
.ifload-fill{height:100%;width:0;background:linear-gradient(90deg,#0e9f8f,#f5a623);border-radius:99px;transition:width .5s}
.ifload-dots{display:flex;justify-content:space-between;margin:0 2px}
.ifload-dot{width:30px;height:30px;border-radius:50%;background:#e1ebe8;color:#fff;display:grid;place-items:center;font-size:13px;font-weight:800;transition:.35s;margin-top:-19px;position:relative;z-index:1}
.ifload-dot.on{background:#0e9f8f;box-shadow:0 0 0 6px rgba(14,159,143,.18)}
.ifload-labs{display:flex;justify-content:space-between;font-size:12.5px;color:#5b7672;margin-top:6px}
.ifload-msg{text-align:center;font-size:14.5px;font-weight:700;margin-top:10px;color:#0e786e}
@media(prefers-reduced-motion:reduce){.ifload-splash,.ifload-part,.ifload-fill,.ifload-dot{transition:none!important}.ifload-sk{animation:none!important}}
</style>
<script>
(function(){
var RM=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
var EN=function(){return document.documentElement.lang==="en";};
/* A 首屏零件拼裝：每會話只播一次，≤1.2s，不擋交互 */
try{
 if(!RM&&!sessionStorage.getItem("ifload-seen")){
  sessionStorage.setItem("ifload-seen","1");
  var parts=[["ESP32-S3",16,16],["OLED",168,16],["INMP441",16,84],["DHT22",168,84],["MAX98357",92,150]];
  var sp=document.createElement("div");sp.className="ifload-splash";sp.setAttribute("aria-hidden","true");
  sp.innerHTML='<div class="ifload-box"><div class="ifload-stage">'+parts.map(function(p){return '<span class="ifload-part" style="left:'+p[1]+'px;top:'+p[2]+'px">'+p[0]+'</span>';}).join("")+'</div><div class="ifload-pct">0%</div><div class="ifload-brand">FabHarbor · 智造港</div><div class="ifload-slogan">由一粒元器件，到一座智慧工廠 · From a single component to a smart factory</div></div>';
  document.body.appendChild(sp);
  var els=sp.querySelectorAll(".ifload-part"),pct=sp.querySelector(".ifload-pct");
  els.forEach(function(e,i){setTimeout(function(){e.classList.add("in");pct.textContent=Math.round((i+1)/els.length*100)+"%";},70*i+40);});
  var dismissed=false;
  function dismiss(){if(dismissed)return;dismissed=true;sp.classList.add("out");setTimeout(function(){sp.remove();},130);}
  sp.addEventListener("click",dismiss);
  setTimeout(dismiss,760);
 }
}catch(e){}
/* C 列表骨架屏：切 Tab 時短暫覆蓋面板 */
function skeleton(panel){
 if(RM||!panel||panel.querySelector(".ifload-skel"))return;
 if(getComputedStyle(panel).position==="static")panel.style.position="relative";
 var sk=document.createElement("div");sk.className="ifload-skel";sk.setAttribute("aria-hidden","true");
 sk.innerHTML=new Array(9).join('<div class="ifload-sk"></div>');
 panel.appendChild(sk);setTimeout(function(){sk.remove();},420);
}
document.addEventListener("click",function(ev){
 var t=ev.target.closest&&ev.target.closest("[data-main-tab]");
 if(t){var p=document.getElementById(t.dataset.mainTab==="bom"?"panel-bom":"panel-pipeline");setTimeout(function(){skeleton(p);},30);}
},true);
/* B 長任務流程光點：拆解/仿真 */
var flowEl=null,flowTimer=null;
function flowStart(msg){
 if(flowEl)return;
 var stages=EN()?["Idea","Simulate","Source","Assemble","Done"]:["創意","仿真","採購","組裝","成品"];
 flowEl=document.createElement("div");flowEl.className="ifload-flow";flowEl.setAttribute("role","status");
 flowEl.innerHTML='<div class="ifload-track"><div class="ifload-fill"></div></div><div class="ifload-dots">'+stages.map(function(s,i){return '<span class="ifload-dot">'+(i+1)+'</span>';}).join("")+'</div><div class="ifload-labs">'+stages.map(function(s){return "<span>"+s+"</span>";}).join("")+'</div><div class="ifload-msg">'+msg+'</div>';
 document.body.appendChild(flowEl);
 var i=0,dots=flowEl.querySelectorAll(".ifload-dot"),fill=flowEl.querySelector(".ifload-fill");
 function step(){if(!flowEl)return;dots.forEach(function(d,j){d.classList.toggle("on",j<=i);});fill.style.width=(i/(stages.length-1)*100)+"%";if(i<stages.length-1)i++;}
 step();flowTimer=setInterval(step,RM?4000:1400);
 setTimeout(flowStop,20000);
}
function flowStop(){if(flowTimer)clearInterval(flowTimer);flowTimer=null;if(flowEl){flowEl.remove();flowEl=null;}}
document.addEventListener("click",function(ev){
 var b=ev.target.closest&&ev.target.closest("#genGo,[data-sim-run],.sim-run-btn");
 if(b&&!b.disabled)flowStart(EN()?"Breaking down your idea…":"正在拆解想法，匹配零件與方案…");
},true);
var genOut=document.getElementById("genOut");
if(genOut&&window.MutationObserver){new MutationObserver(function(){if(genOut.textContent.trim())setTimeout(flowStop,600);}).observe(genOut,{childList:true,subtree:true});}
window.__ifload={skeleton:skeleton,flowStart:flowStart,flowStop:flowStop};
})();
</script>
<!-- IFLOAD:END -->


<script>
/* 2026-12-23 交互升級：敍事揭示/收起、CTA、toast、回頂、粘性收縮、錨點時長、卡片鍵盤補齊 */
(function(){
"use strict";
var RM=window.matchMedia&&matchMedia("(prefers-reduced-motion: reduce)").matches;
/* toast（統一） */
var toastEl=null,toastTimer=null;
window.ohbToast=function(msg){
  if(!toastEl){toastEl=document.createElement("div");toastEl.className="ohb-toast";
    toastEl.setAttribute("role","status");toastEl.setAttribute("aria-live","polite");
    document.body.appendChild(toastEl);}
  toastEl.textContent=msg;
  requestAnimationFrame(function(){toastEl.classList.add("show");});
  clearTimeout(toastTimer);
  toastTimer=setTimeout(function(){toastEl.classList.remove("show");},2400);
};
/* 滾動揭示 */
var revealEls=document.querySelectorAll(".reveal");
if(RM||!window.IntersectionObserver){revealEls.forEach(function(el){el.classList.add("in");});}
else{
  var io=new IntersectionObserver(function(es){es.forEach(function(en){
    if(en.isIntersecting){en.target.classList.add("in");io.unobserve(en.target);}});},
    {threshold:.18});
  revealEls.forEach(function(el){io.observe(el);});
}
/* 敍事收起/展開（記憶） */
var narrative=document.getElementById("narrative"),nt=document.getElementById("narrativeToggle");
function setCollapsed(on){
  if(!narrative||!nt) return;
  narrative.classList.toggle("collapsed",on);
  nt.setAttribute("aria-expanded",String(!on));
  var tg={zh:["收起","展開"],en:["Collapse","Expand"],ja:["閉じる","開く"],ko:["접기","펼치기"]}[document.documentElement.lang]||["收起","展開"];nt.textContent=tg[on?1:0];
  try{localStorage.setItem("ohb-narrative",on?"collapsed":"open");}catch(e){}
}
try{if(localStorage.getItem("ohb-narrative")==="collapsed")setCollapsed(true);}catch(e){}
if(nt)nt.addEventListener("click",function(){
  setCollapsed(!narrative.classList.contains("collapsed"));});
/* 移動端搜索短 placeholder */
var qInput=document.getElementById("q");
if(qInput&&window.matchMedia&&matchMedia("(max-width: 720px)").matches)
  qInput.placeholder="搜索零件…";
/* CTA 進 Tab */
document.querySelectorAll("[data-cta-tab]").forEach(function(b){
  b.addEventListener("click",function(){
    if(window.__ohbShowTab)window.__ohbShowTab(b.dataset.ctaTab,true);
  });
});
/* 粘性層滾動收縮 + 回頂鈕 */
var backtop=document.createElement("button");
backtop.type="button";backtop.className="backtop";backtop.textContent="↑";
backtop.setAttribute("aria-label","回到頂部");
backtop.addEventListener("click",function(){
  window.scrollTo({top:0,behavior:RM?"auto":"smooth"});});
document.body.appendChild(backtop);
var ticking=false;
function onScroll(){
  document.body.classList.toggle("scrolled",window.scrollY>24);
  backtop.classList.toggle("show",window.scrollY>600);
  ticking=false;
}
window.addEventListener("scroll",function(){
  if(!ticking){ticking=true;requestAnimationFrame(onScroll);}},{passive:true});
onScroll();
/* 錨點平滑時長（距離自適應 240–640ms；深鏈 #idea-/#ext- 交給抽屜邏輯） */
document.addEventListener("click",function(e){
  var a=e.target.closest&&e.target.closest('a[href^="#"]');if(!a)return;
  var h=a.getAttribute("href");
  if(!h||h==="#"||/^#(idea|ext)-\d+$/.test(h))return;
  var target=document.getElementById(h.slice(1));if(!target)return;
  e.preventDefault();
  var topbarH=parseInt(getComputedStyle(document.documentElement)
    .getPropertyValue("--topbar-h"))||61;
  var mtH=parseInt(getComputedStyle(document.documentElement)
    .getPropertyValue("--maintabs-h"))||72;
  var fb=document.querySelector(".flowbar");
  var fbH=(fb&&fb.offsetParent!==null)?fb.offsetHeight:0;
  var dest=Math.max(0,target.getBoundingClientRect().top+window.scrollY-topbarH-mtH-fbH-14);
  try{history.pushState(null,"",h);}catch(err){}
  if(RM){window.scrollTo(0,dest);return;}
  var start=window.scrollY,dist=dest-start;
  var dur=Math.min(640,Math.max(240,Math.abs(dist)*0.35));
  var t0=null;
  function frame(t){
    if(!t0)t0=t;
    var k=Math.min(1,(t-t0)/dur),ease=1-Math.pow(1-k,3);
    window.scrollTo(0,start+dist*ease);
    if(k<1)requestAnimationFrame(frame);
  }
  requestAnimationFrame(frame);
});
/* 卡片內鏈接不觸發整卡打開；零件卡 Enter/Space 打開 3D（無 3D 則打開價格來源） */
document.addEventListener("click",function(e){
  var link=e.target.closest&&e.target.closest(
    "[data-open-idea] a,[data-open-example] a,[data-open-external] a");
  if(link)e.stopPropagation();
},true);
document.addEventListener("keydown",function(e){
  if(e.key!=="Enter"&&e.key!==" ")return;
  var card=e.target.closest&&e.target.closest("#parts .card");
  if(!card||e.target!==card)return;
  var btn=card.querySelector("[data-model3d]");
  var link=card.querySelector(".src a");
  if(btn){e.preventDefault();btn.click();}
  else if(link&&e.key==="Enter"){e.preventDefault();link.click();}
});
})();
</script>
</body>
</html>
"""


# --- 動手實驗室獨立頁 lab.html 生成（2026-12-25 層級重構）---
# 與 hardware/index 同級：CSS 複用主頁面 <style>，內容由 plab_snippet 注入 #lab-root。
# 本函數在開源 scripts/build.py 與網站 build_page.py 各存一份，改動須兩處同步。
def build_lab_html(css, snippet, hw_url, canonical, og_image, favicon, umami_id=None):
    umami = ""
    title = "動手實驗室 · 20 個電子小實驗｜FabHarbor · 智造港"
    desc = ("動動手，直觀瞭解常見電子知識：20 個小實驗按 6 個階段排，改一個變量，看數字和 3D 一起變。"
            "LED 限流、舵機脈寬、上拉下拉、去抖、PWM、MOSFET 續流、H 橋、聖誕樹點燈——在這裏弄壞，不花錢。")
    return """<!DOCTYPE html>
<html lang="zh-HK" data-theme="light">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#f0f2f5">
<title>__TITLE__</title>
<meta name="description" content="__DESC__">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="__CANONICAL__">
<link rel="alternate" hreflang="zh-HK" href="__CANONICAL__">
<link rel="alternate" hreflang="en" href="__CANONICAL__?lang=en">
<link rel="alternate" hreflang="ja" href="__CANONICAL__?lang=ja">
<link rel="alternate" hreflang="ko" href="__CANONICAL__?lang=ko">
<link rel="alternate" hreflang="x-default" href="__CANONICAL__">
<meta property="og:type" content="website">
<meta property="og:site_name" content="FabHarbor · 智造港">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__DESC__">
<meta property="og:url" content="__CANONICAL__">
<meta property="og:image" content="__OGIMG__">
<meta property="og:locale" content="zh_HK">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="__TITLE__">
<meta name="twitter:description" content="__DESC__">
<meta name="twitter:image" content="__OGIMG__">
<link rel="icon" href="__FAVICON__" type="image/svg+xml">
__UMAMI__
<script>(function(){try{var p=localStorage.getItem("ohb-theme")||"system";
var dark=p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches);
document.documentElement.dataset.theme=dark?"dark":"light";}catch(e){}})();</script>
<style>__CSS__</style>
<style>
.lab-hero{padding:34px 0 6px}
.lab-hero h1{font-size:clamp(30px,5vw,44px);margin:6px 0 10px;line-height:1.2}
.lab-hero .lede{color:var(--muted,#5b6b62);line-height:1.75;max-width:760px;font-size:16px;margin:0}
.lab-hero-links{display:flex;gap:10px;flex-wrap:wrap;margin-top:16px}
.lab-hero-links a{display:inline-block;padding:10px 18px;border-radius:999px;font-weight:700;text-decoration:none;border:1px solid var(--line,#dce8e0);color:inherit;background:var(--surface,#fff)}
.lab-hero-links a.primary{background:var(--accent,#0e9f8f);border-color:transparent;color:var(--accent-ink,#fff)}
#labLangSel{white-space:nowrap;flex:none;min-height:40px;padding:8px 10px;border:1px solid var(--line,#d9e1dc);border-radius:999px;background:var(--surface,#fff);color:inherit;cursor:pointer;font-size:14px;font-weight:700}
.topnav a[aria-current="page"]{color:var(--accent,#0e9f8f);font-weight:800}
.lab-hero-art{display:block;width:100%;max-width:600px;margin-top:18px;border-radius:16px;border:1px solid var(--line,#dce8e0);box-shadow:var(--shadow);background:var(--surface,#fff)}
</style>
</head>
<body>
<div class="topbar"><div class="topbar-in">
  <a class="brand" href="__HW__" aria-label="FabHarbor · 智造港"><img class="brand-logo brand-logo-light" src="assets/brand/logo.svg" alt="FabHarbor · 智造港"><img class="brand-logo brand-logo-dark" src="assets/brand/logo-dark.svg" alt="FabHarbor · 智造港"></a>
  <nav class="topnav" aria-label="頁面導航">
    <a href="__HW__#parts-sec-title" data-labnav="bom">BOM 價格冊</a><a href="__HW__#ideas-sec" data-labnav="pipe">創意流水線</a><a href="__HW__#pcb-check" data-labnav="pcb">PCB 檢查卡</a><a href="lab.html" aria-current="page" data-labnav="lab">動手實驗室</a><a href="esp.html" data-labnav="esp">ESP 工程課</a>
  </nav>
  <select id="labLangSel" aria-label="語言 / Language">
    <option value="zh">中文</option><option value="en">English</option><option value="ja">日本語</option><option value="ko">한국어</option>
  </select>
  <div class="seg" role="group" aria-label="主題切換">
    <button type="button" data-theme-btn="light" aria-pressed="false">淺色</button>
    <button type="button" data-theme-btn="dark" aria-pressed="false">深色</button>
    <button type="button" data-theme-btn="system" aria-pressed="false">跟隨系統</button>
  </div>
</div></div>
<div class="wrap">
<header class="lab-hero" id="lab-hero">
  <p class="stage-eyebrow" style="margin:0" data-labhero="kick">動手實驗室 · Hands-on Lab</p>
  <h1 data-labhero="h1">動手實驗室</h1>
  <p class="lede" data-labhero="lede">動動手，直觀瞭解常見電子知識。20 個小實驗按 6 個階段排：從零學電子，到搭建你自己的 Lab。改一個變量，看數字和 3D 一起變。電阻太小會燒 LED，燈帶太亮會拖垮 USB——在這裏弄壞，不花錢。</p>
  <div class="lab-hero-links">
    <a class="primary" href="__HW__" data-labhero="back">← 回智造港（BOM 價格冊 / 創意流水線）</a>
    <a href="__HW__#pcb-check" data-labhero="pcb">🧾 PCB 下單前檢查卡</a>
    <a href="esp.html" data-labhero="esp">ESP 工程課</a>
  </div>
  <img class="lab-hero-art" src="assets/brand/hero.svg" alt="FabHarbor · 智造港：由一粒元器件，到一座智慧工廠" loading="lazy">
</header>
<main id="lab-root"></main>
<footer>
  <p data-labhero="foot">教學模擬：公式與量程按真實器件，3D 為重建示意、非實測。故意弄壞模式只在屏幕上壞，真機別試。聖誕樹點燈為參考實現原樣複製，來源不明，不冒充原創。</p>
  <p>© FabHarbor · 智造港 · 代碼基於 MIT 授權的 open-hardware-bom 獨立改造，詳見 LICENSE 與 CREDITS.md。</p>
</footer>
</div>
<script>window.__LAB_HW_URL__="__HW__";window.__LAB_URL__="lab.html";</script>
__SNIPPET__
<script>
(function(){
var D={
 zh:{kick:"動手實驗室 · Hands-on Lab",h1:"動手實驗室",lede:"動動手，直觀瞭解常見電子知識。20 個小實驗按 6 個階段排：從零學電子，到搭建你自己的 Lab。改一個變量，看數字和 3D 一起變。電阻太小會燒 LED，燈帶太亮會拖垮 USB——在這裏弄壞，不花錢。",back:"← 回智造港（BOM 價格冊 / 創意流水線）",pcb:"🧾 PCB 下單前檢查卡",foot:"教學模擬：公式與量程按真實器件，3D 為重建示意、非實測。故意弄壞模式只在屏幕上壞，真機別試。聖誕樹點燈為參考實現原樣複製，來源不明，不冒充原創。",bom:"BOM 價格冊",pipe:"創意流水線",pcbnav:"PCB 檢查卡",lab:"動手實驗室",esp:"ESP 工程課",title:"動手實驗室 · 20 個電子小實驗｜FabHarbor · 智造港"},
 en:{kick:"Hands-on Lab",h1:"Hands-on Lab",lede:"Get hands-on and see how common electronics work. 20 experiments in 6 stages, from zero to building your own lab. Change one value and watch the numbers and the 3D move together. Too little resistance burns the LED, too bright a strip drags USB down — breaking things here costs nothing.",back:"← Back to FabHarbor (BOM Price Book / Pipeline)",pcb:"🧾 PCB pre-order checklist",foot:"Teaching simulation: real formulas and ranges, rebuilt 3D illustration, not measured data. Break-it mode only breaks on screen. The Christmas tree is a reference implementation copied as-is; origin unknown, not claimed as original.",bom:"BOM Price Book",pipe:"Idea Pipeline",pcbnav:"PCB Checklist",lab:"Hands-on Lab",esp:"ESP Course",title:"Hands-on Lab · 20 electronics experiments | FabHarbor"},
 ja:{kick:"ハンズオンラボ",h1:"ハンズオンラボ",lede:"手を動かして、身近な電子の知識を直感的に。実験20件を6段階に配置。値を1つ変えると數字と3Dが一緒に動きます。抵抗が小さすぎればLEDが焼け、LEDテープが明るすぎればUSBが落ちる——ここで壊してもお金はかかりません。",back:"← FabHarborに戻る（BOM価格表 / パイプライン）",pcb:"🧾 PCB発注前チェックカード",foot:"教育用シミュレーション：公式とレンジは実物準拠、3Dは再構成の模式図で実測ではありません。クリスマスツリーは參考実裝をそのまま複製したもので、出典不明・自作とは主張しません。",bom:"BOM価格表",pipe:"アイデア・パイプライン",pcbnav:"PCBチェック",lab:"ハンズオンラボ",esp:"ESPコース",title:"ハンズオンラボ · 電子実験20件 | FabHarbor"},
 ko:{kick:"핸즈온 랩",h1:"핸즈온 랩",lede:"직접 만져 보며 흔한 전자 지식을 직관적으로. 실험 20개를 6단계로 배치했습니다. 값 하나를 바꾸면 숫자와 3D가 함께 움직입니다. 저항이 너무 작으면 LED가 타고, LED 스트립이 너무 밝으면 USB가 버티지 못합니다 — 여기서 망가뜨리는 건 공짜입니다.",back:"← FabHarbor로 돌아가기 (BOM 가격표 / 파이프라인)",pcb:"🧾 PCB 주문 전 체크카드",foot:"교육용 시뮬레이션: 공식과 범위는 실제 소자 기준, 3D는 재구성 일러스트로 실측이 아닙니다. 크리스마스 트리는 참고 구현을 그대로 복사한 것으로, 출처 미상이며 자작이라 주장하지 않습니다.",bom:"BOM 가격표",pipe:"아이디어 파이프라인",pcbnav:"PCB 체크카드",lab:"핸즈온 랩",esp:"ESP 강좌",title:"핸즈온 랩 · 전자 실험 20개 | FabHarbor"}};
function lang(){var q=new URLSearchParams(location.search).get("lang");
 var v=q||localStorage.getItem("ohb-lang")||"zh";
 v=String(v).slice(0,2);return D[v]?v:"zh";}
var L=lang(),T=D[L];
document.documentElement.lang=L==="zh"?"zh-HK":L;document.title=T.title;
document.querySelectorAll("[data-labhero]").forEach(function(el){var k=el.dataset.labhero;if(T[k])el.textContent=T[k];});
document.querySelectorAll("[data-labnav]").forEach(function(el){var k=el.dataset.labnav==="pcb"?"pcbnav":el.dataset.labnav;if(T[k])el.textContent=T[k];});
var sel=document.getElementById("labLangSel");sel.value=L;
sel.addEventListener("change",function(){
 try{localStorage.setItem("ohb-lang",sel.value);}catch(e){}
 var u=new URL(location.href);u.searchParams.set("lang",sel.value);location.href=u.toString();});
function applyTheme(p){
 var dark=p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches);
 document.documentElement.dataset.theme=dark?"dark":"light";
 document.documentElement.dataset.themePref=p;
 document.querySelectorAll("[data-theme-btn]").forEach(function(b){
  b.setAttribute("aria-pressed",String(b.dataset.themeBtn===p));});}
var pref="system";try{pref=localStorage.getItem("ohb-theme")||"system";}catch(e){}
applyTheme(pref);
document.querySelectorAll("[data-theme-btn]").forEach(function(b){
 b.addEventListener("click",function(){pref=b.dataset.themeBtn;
  try{localStorage.setItem("ohb-theme",pref);}catch(e){}applyTheme(pref);});});
})();
</script>
</body>
</html>
""".replace("__TITLE__", title).replace("__DESC__", desc) \
   .replace("__CANONICAL__", canonical).replace("__OGIMG__", og_image) \
   .replace("__FAVICON__", favicon).replace("__UMAMI__", umami) \
   .replace("__HW__", hw_url).replace("__CSS__", css).replace("__SNIPPET__", snippet)

def main():
    parts_doc = load("parts.json")
    projects = load("projects.json")
    sim = load("sim-validation.json")
    ideas_doc = load("ideas.json")
    rules_path = ROOT / "data" / "decompose-rules.json"
    decompose_rules = (json.loads(rules_path.read_text(encoding="utf-8"))
                       if rules_path.exists() else {"rules": [], "constraints": [], "fallback": None})
    parts = parts_doc["parts"]
    errors = validate(parts, projects)
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(" -", e)
        return 1
    write_csv(parts)
    models_doc = load("models.json") if (ROOT / "data" / "models.json").exists() else {"models": {}}
    data = {"parts": parts, "models": {k: v for k, v in models_doc.get("models", {}).items() if v.get("show3d") is not False},  # 2026-12-27: 無開源文檔依據不展示3D
            "examples": projects["examples"],
            "external": projects["externalProjects"], "sim": sim, "ideasDoc": ideas_doc,
            "decomposeRules": decompose_rules}
    embedded = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", embedded)
    if 'rel="icon"' not in html:
        html = html.replace("</title>", '</title>\n<link rel="icon" href="assets/brand/favicon.svg" type="image/svg+xml">', 1)
    # 層級重構（2026-12-25）：index 三 tab（BOM/流水線/PCB 檢查卡），動手實驗室獨立頁 lab.html
    _pcb = ROOT / "scripts" / "pcb_snippet.html"
    if _pcb.exists() and "PCBCHK:START" not in html:
        html = html.replace("</body>", _pcb.read_text(encoding="utf-8") + "\n</body>", 1)
    _pd = ROOT / "scripts" / "part_detail_snippet.html"
    if _pd.exists() and "PARTDETAIL:START" not in html:
        html = html.replace("</body>", _pd.read_text(encoding="utf-8") + "\n</body>", 1)
    _klang = ROOT / "scripts" / "kaataa_lang_snippet.html"
    if _klang.exists() and "OHB-KAATAA-LANG-v1" not in html:
        html = html.replace("</body>", _klang.read_text(encoding="utf-8") + "\n</body>", 1)
    # FabHarbor Cockpit 模組化注入（保留單一可重現建置來源）
    if (ROOT / "assets" / "cockpit" / "cockpit.js").exists() and "assets/cockpit/cockpit.js" not in html:
        html = html.replace("</body>", '<script src="assets/cockpit/cockpit.js" defer></script>\n</body>', 1)
    # 動態計數（2026-12-27）：模板裏的 1215+/30/63 按 data 實際條數校正，擴充不寫死
    import re as _re2
    _np, _ni, _ne = len(parts), len(ideas_doc.get("ideas", [])), len(projects["externalProjects"])
    html = _re2.sub(r"\d+\+ 項", f"{_np}+ 項", html)
    html = _re2.sub(r"\d+\+ parts", f"{_np}+ parts", html)
    html = _re2.sub(r"\d+點以上", f"{_np}點以上", html)
    html = _re2.sub(r"\d+개 이상", f"{_np}개 이상", html)
    html = _re2.sub(r"\d+ 個點子、\d+ 個外部項目", f"{_ni} 個點子、{_ne} 個外部項目", html)
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    _plab = ROOT / "scripts" / "plab_snippet.html"
    if _plab.exists():
        import re as _re
        _m = _re.search(r"<style>(.*?)</style>", TEMPLATE, _re.S)
        _lab_html = build_lab_html(
            _m.group(1) if _m else "", _plab.read_text(encoding="utf-8"),
            hw_url="index.html",
            canonical="lab.html",
            og_image="assets/brand/hero.svg",
            favicon="assets/brand/favicon.svg")
        (ROOT / "lab.html").write_text(_lab_html, encoding="utf-8")
        print("Wrote lab.html (Hands-on Lab standalone page)")
    print(f"OK: {len(parts)} parts ({sum(p['verified'] for p in parts)} verified, "
          f"{sum(p['priceLow'] is None for p in parts)} unverified, "
          f"{sum(bool(p['image']) for p in parts)} with image), "
          f"{len(projects['examples'])} examples, {len(projects['externalProjects'])} external projects")
    print("Wrote index.html and data/parts.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
