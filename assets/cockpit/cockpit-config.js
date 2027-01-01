/* FabHarbor Cockpit Configuration & Bootloader
 * Edit window.FABHARBOR_DEFAULT_CONFIG on dedicated style/* or layout/* branches
 * to ship any preset out-of-the-box while retaining URL query overrides.
 */
(function () {
  "use strict";

  window.FABHARBOR_DEFAULT_CONFIG = { style: "g2", layout: "l2", role: "supply" };

  var VALID_STYLES = { g1: 1, g2: 1, g3: 1, g4: 1 };
  var VALID_LAYOUTS = { l1: 1, l2: 1, l3: 1 };
  var VALID_ROLES = { gov: 1, supply: 1, dev: 1, admin: 1 };
  var VALID_THEMES = { light: 1, dark: 1, system: 1 };

  var def = window.FABHARBOR_DEFAULT_CONFIG;
  var style = VALID_STYLES[def.style] ? def.style : "g2";
  var layout = VALID_LAYOUTS[def.layout] ? def.layout : "l1";
  var role = VALID_ROLES[def.role] ? def.role : "gov";
  var noanim = false;

  try {
    var params = new URLSearchParams(window.location.search);
    var qStyle = (params.get("style") || params.get("preset") || "").toLowerCase();
    var qLayout = (params.get("layout") || "").toLowerCase();
    var qRole = (params.get("role") || "").toLowerCase();
    var qTheme = (params.get("theme") || "").toLowerCase();
    var qLang = (params.get("lang") || "").toLowerCase();

    if (VALID_STYLES[qStyle]) style = qStyle;
    if (VALID_LAYOUTS[qLayout]) layout = qLayout;
    if (VALID_ROLES[qRole]) role = qRole;
    if (params.get("noanim") === "1") noanim = true;

    if (VALID_THEMES[qTheme]) {
      var dark = qTheme === "dark" || (qTheme === "system" && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches);
      document.documentElement.dataset.theme = dark ? "dark" : "light";
      document.documentElement.dataset.themePref = qTheme;
      try { localStorage.setItem("ohb-theme", qTheme); } catch (e) {}
    }

    if (qLang === "en" || qLang === "zh" || qLang === "zh-hk") {
      try { localStorage.setItem("ohb-lang", qLang === "en" ? "en" : "zh"); } catch (e) {}
    }
  } catch (e) {}

  var html = document.documentElement;
  html.dataset.fhStyle = style;
  html.dataset.fhLayout = layout;
  html.dataset.fhRole = role;
  if (noanim) html.dataset.fhNoanim = "1";

  window.FABHARBOR_CONFIG = {
    style: style,
    layout: layout,
    role: role,
    noanim: noanim,
    defaults: { style: def.style, layout: def.layout, role: def.role }
  };
})();
