const API_KEY = localStorage.getItem("xenoblx-api-key") || "xenoblx-local-key";
const LS_FORMULA = "xenoblx-formula-v1";
const LS_THEME = "xenoblx-theme";
const LS_LANG = "xenoblx-lang";

const state = {
  lang: localStorage.getItem(LS_LANG) || "pt-BR",
  formula: { name: "", ph: null, process: "", claim: "", components: [] },
  treatments: [],
  hspScene: null,
  lastStability: null,
};

const I18N = {
  "pt-BR": {
    "tagline": "formulacao cosmestica auditavel",
    "nav.mesa": "Mesa", "nav.relatorio": "Relatorio", "nav.otimizador": "Otimizador",
    "nav.biblioteca": "Biblioteca", "nav.estabilidade": "Estabilidade", "nav.benchmark": "Benchmark",
    "nav.biosensor": "Biossensor", "nav.hair": "Simulador capilar", "nav.config": "Configuracoes",
    "bench.title": "Mesa de Formulacao", "bench.hint": "Adicione componentes em % e avalie: observacoes auditaveis aparecem com regra, fonte e confianca. Montar uma formula leva menos de 60s.",
    "bench.evaluate": "Avaliar (Ctrl+S)", "bench.report": "Gerar relatorio", "bench.example": "Carregar exemplo",
    "bench.add": "Adicionar", "bench.total": "Total:", "bench.totalWarn": "A soma deve ser ~100%.",
    "report.title": "Relatorio de discurso", "report.download": "Baixar Markdown",
    "opt.title": "Otimizador multiobjetivo", "opt.hint": "Ajuste os pesos, execute e abra qualquer resultado na mesa. O YAML exportado reproduz o resultado com seed e versoes.",
    "opt.run": "Otimizar", "opt.open": "abrir na mesa", "opt.seed": "seed:",
    "lib.title": "Biblioteca de ingredientes", "lib.search": "Buscar", "lib.viewer3d": "Molecula 3D via PubChem (3Dmol.js).",
    "lib.badge.curated": "curado", "lib.badge.pubchem": "PubChem", "lib.badge.cosing": "COSING",
    "lib.badge.mixture_or_polymer": "mistura/polimero", "lib.badge.unresolved": "nao resolvido",
    "stab.title": "Estabilidade (HSPiT)", "stab.hint": "Esfera HSP interativa: arraste para rotacionar. Cada ponto e uma fase da formula; a distancia Ra estima o risco de separacao.",
    "bench2.title": "Benchmark", "bench2.openmix": "Comparar com OpenMix", "bench2.skintwin": "Comparar com SkinTwin",
    "bio.title": "Ler biossensor", "bio.hint": "Informe o RGB capturado da cor (batom, unha ou tatuagem). Substratos nao validados tem confianca reduzida.",
    "bio.read": "Ler pH",
    "hair.title": "Simulador capilar", "hair.hint": "Monte a timeline de tratamentos (descoloracao, progressiva, calor) e simule o impacto acumulado na fibra.",
    "hair.add": "Adicionar tratamento", "hair.sim": "Simular",
    "conf.title": "Configuracoes", "conf.learn": "Modo aprendiz (tooltips extras)",
    "conf.offline": "Offline-first: o app shell funciona sem internet via service worker; a API precisa estar no ar para inferencias.",
    "conf.disclaimer": "Disclaimer: analise computacional auditavel. Nao e prescricao medica nem garantia de seguranca. Toda inferencia fisica declara modelo e limitacoes.",
    "footer": "xenoblx — AGPL-3.0 (core) / MIT (app). Dados curados INCI->SMILES; fallback PubChem/COSING.",
    "obs.title": "Painel de observacoes", "obs.none": "Nenhuma observacao disparada.",
    "obs.rationale": "Por que isso dispara?", "obs.substructure": "Subestrutura que acionou a regra:",
    "stab.panel": "Estabilidade estimada", "stab.risk": "Risco", "stab.model": "Modelo", "stab.conf": "Confianca",
    "stab.limitations": "Limitacoes", "stab.distance": "Distancia Ra entre fases",
  },
  "en-US": {
    "tagline": "auditable cosmetic formulation",
    "nav.mesa": "Bench", "nav.relatorio": "Report", "nav.otimizador": "Optimizer",
    "nav.biblioteca": "Library", "nav.estabilidade": "Stability", "nav.benchmark": "Benchmark",
    "nav.biosensor": "Biosensor", "nav.hair": "Hair simulator", "nav.config": "Settings",
    "bench.title": "Formulation Bench", "bench.hint": "Add components in % and evaluate: auditable observations appear with rule, source and confidence. Assembling a formula takes under 60s.",
    "bench.evaluate": "Evaluate (Ctrl+S)", "bench.report": "Generate report", "bench.example": "Load example",
    "bench.add": "Add", "bench.total": "Total:", "bench.totalWarn": "The sum should be ~100%.",
    "report.title": "Discourse report", "report.download": "Download Markdown",
    "opt.title": "Multiobjective optimizer", "opt.hint": "Adjust weights, run and open any result on the bench. The exported YAML reproduces the result with seed and versions.",
    "opt.run": "Optimize", "opt.open": "open on bench", "opt.seed": "seed:",
    "lib.title": "Ingredient library", "lib.search": "Search", "lib.viewer3d": "3D molecule via PubChem (3Dmol.js).",
    "lib.badge.curated": "curated", "lib.badge.pubchem": "PubChem", "lib.badge.cosing": "COSING",
    "lib.badge.mixture_or_polymer": "mixture/polymer", "lib.badge.unresolved": "unresolved",
    "stab.title": "Stability (HSPiT)", "stab.hint": "Interactive HSP sphere: drag to rotate. Each dot is a formula phase; the Ra distance estimates phase separation risk.",
    "bench2.title": "Benchmark", "bench2.openmix": "Compare with OpenMix", "bench2.skintwin": "Compare with SkinTwin",
    "bio.title": "Read biosensor", "bio.hint": "Enter the RGB captured from the color (lipstick, nail or tattoo). Non-validated substrates carry reduced confidence.",
    "bio.read": "Read pH",
    "hair.title": "Hair simulator", "hair.hint": "Build the treatment timeline (bleach, progressive, heat) and simulate the cumulative impact on the fiber.",
    "hair.add": "Add treatment", "hair.sim": "Simulate",
    "conf.title": "Settings", "conf.learn": "Learner mode (extra tooltips)",
    "conf.offline": "Offline-first: the app shell works without internet via service worker; the API must be up for inference.",
    "conf.disclaimer": "Disclaimer: auditable computational analysis. Not medical prescription nor safety guarantee. Every physical inference declares model and limitations.",
    "footer": "xenoblx — AGPL-3.0 (core) / MIT (app). Curated INCI->SMILES data; PubChem/COSING fallback.",
    "obs.title": "Observations panel", "obs.none": "No observations triggered.",
    "obs.rationale": "Why does this trigger?", "obs.substructure": "Substructure that triggered the rule:",
    "stab.panel": "Estimated stability", "stab.risk": "Risk", "stab.model": "Model", "stab.conf": "Confidence",
    "stab.limitations": "Limitations", "stab.distance": "Ra distance between phases",
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N["pt-BR"][key] || key;
}

function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.getAttribute("data-i18n"));
  });
  document.documentElement.lang = state.lang;
  const langBtn = document.getElementById("lang-toggle");
  if (langBtn) langBtn.textContent = state.lang;
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", "X-API-Key": API_KEY, ...(options.headers || {}) },
  });
  if (!res.ok) {
    const detail = await res.text();
    throw new Error(`HTTP ${res.status}: ${detail.slice(0, 300)}`);
  }
  const type = res.headers.get("content-type") || "";
  return type.includes("json") ? res.json() : res.text();
}

const $ = (id) => document.getElementById(id);

function formulaPayload() {
  return {
    name: state.formula.name || "formula",
    ph: state.formula.ph,
    process: state.formula.process,
    claim: state.formula.claim,
    components: state.formula.components,
  };
}

function saveFormula() {
  localStorage.setItem(LS_FORMULA, JSON.stringify({ ...state.formula, treatments: state.treatments }));
}

function loadFormula() {
  try {
    const raw = localStorage.getItem(LS_FORMULA);
    if (!raw) return;
    const saved = JSON.parse(raw);
    state.formula = {
      name: saved.name || "",
      ph: saved.ph ?? null,
      process: saved.process || "",
      claim: saved.claim || "",
      components: Array.isArray(saved.components) ? saved.components : [],
    };
    state.treatments = Array.isArray(saved.treatments) ? saved.treatments : [];
  } catch {
    state.formula = { name: "", ph: null, process: "", claim: "", components: [] };
  }
}

const TABS = ["mesa", "relatorio", "otimizador", "biblioteca", "estabilidade", "benchmark", "biosensor", "hair", "config"];

function buildTabs() {
  const nav = $("tabs");
  TABS.forEach((tab) => {
    const btn = document.createElement("button");
    btn.dataset.tab = tab;
    btn.setAttribute("data-i18n", `nav.${tab}`);
    btn.textContent = t(`nav.${tab}`);
    btn.addEventListener("click", () => showTab(tab));
    nav.appendChild(btn);
  });
  showTab("mesa");
}

function showTab(tab) {
  document.querySelectorAll("main .tab").forEach((s) => s.classList.add("hidden"));
  const section = $(`tab-${tab}`);
  if (section) section.classList.remove("hidden");
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
}

function renderComponents() {
  const tbody = $("components-table").querySelector("tbody");
  tbody.innerHTML = "";
  state.formula.components.forEach((c, idx) => {
    const tr = document.createElement("tr");
    const tdName = document.createElement("td");
    tdName.textContent = c.inci;
    const tdPct = document.createElement("td");
    tdPct.textContent = c.pct;
    const tdPhase = document.createElement("td");
    tdPhase.textContent = c.phase;
    const tdDel = document.createElement("td");
    const del = document.createElement("button");
    del.className = "ghost";
    del.textContent = "x";
    del.setAttribute("aria-label", `remove ${c.inci}`);
    del.addEventListener("click", () => {
      state.formula.components.splice(idx, 1);
      renderComponents();
      saveFormula();
    });
    tdDel.appendChild(del);
    tr.append(tdName, tdPct, tdPhase, tdDel);
    tbody.appendChild(tr);
  });
  const total = state.formula.components.reduce((s, c) => s + Number(c.pct || 0), 0);
  $("total-pct").textContent = `${total.toFixed(1)}%`;
  $("total-warn").classList.toggle("hidden", Math.abs(total - 100) < 0.5);
  const names = state.formula.components.map((c) => c.inci);
  renderLearnTooltips(names);
}

function renderLearnTooltips(names) {
  const panel = $("obs-panel");
  if (!panel || !document.getElementById("learn-mode")?.checked) return;
  const tip = panel.querySelector(".learn-tip");
  if (names.length && !tip) {
    const p = document.createElement("p");
    p.className = "hint learn-tip";
    p.textContent = state.lang === "pt-BR"
      ? "Dica: todo alerta aponta regra, fonte e confianca; clique em 'Por que isso dispara?' para ver a explicacao quimica."
      : "Tip: every alert points to rule, source and confidence; open 'Why does this trigger?' for the chemistry explanation.";
    panel.prepend(p);
  }
}

function renderObservations(observations) {
  const panel = $("obs-panel");
  panel.innerHTML = `<h3>${t("obs.title")}</h3>`;
  if (!observations.length) {
    panel.insertAdjacentHTML("beforeend", `<p class="hint">${t("obs.none")}</p>`);
    return;
  }
  const order = ["critical", "regulatory", "high", "medium", "low", "info"];
  const groups = {};
  observations.forEach((o) => {
    (groups[o.severity] = groups[o.severity] || []).push(o);
  });
  order.forEach((sev) => {
    (groups[sev] || []).forEach((o) => {
      const div = document.createElement("div");
      div.className = `obs sev-${o.severity}`;
      const badges = `<span class="badge">${o.rule_id}</span><span class="badge">conf ${(o.confidence * 100).toFixed(0)}%</span>` +
        (o.source ? `<span class="badge">fonte: ${o.source}</span>` : "");
      const matched = o.matched_components?.length ? ` <em>(${o.matched_components.join(", ")})</em>` : "";
      div.innerHTML = `<strong>${o.message}</strong>${matched}<div>${badges}</div>`;
      const details = document.createElement("details");
      details.innerHTML = `<summary>${t("obs.rationale")}</summary><p class="hint">${o.rationale || "-"}</p>`;
      div.appendChild(details);
      if (o.substructure_smiles) {
        const holder = document.createElement("div");
        const label = document.createElement("p");
        label.className = "hint";
        label.textContent = t("obs.substructure");
        holder.appendChild(label);
        const canvas = document.createElement("div");
        canvas.className = "substructure";
        holder.appendChild(canvas);
        details.appendChild(holder);
        setTimeout(() => drawSubstructure(canvas, o.substructure_smiles), 0);
      }
      panel.appendChild(div);
    });
  });
}

function drawSubstructure(el, smiles) {
  try {
    if (window.SmilesDrawer && window.SmilesDrawer.SvgDrawer) {
      const drawer = new window.SmilesDrawer.SvgDrawer({ width: 260, height: 160 });
      window.SmilesDrawer.parse(smiles, (tree) => drawer.draw(tree, el, "light"), () => { el.textContent = smiles; });
      return;
    }
  } catch {}
  el.textContent = smiles;
}

function renderStability(stability) {
  state.lastStability = stability;
  const panel = $("stability-panel");
  if (!stability) { panel.innerHTML = ""; return; }
  const lims = (stability.limitations || []).map((l) => `<li>${l}</li>`).join("");
  panel.innerHTML = `
    <h3>${t("stab.panel")}</h3>
    <div class="card">
      <p><strong>${t("stab.model")}:</strong> ${stability.model} v${stability.model_version} &middot; ${t("stab.conf")}: ${(stability.confidence * 100).toFixed(0)}%</p>
      <p><strong>${t("stab.risk")}:</strong> <span class="badge">${stability.risk}</span> (score ${Number(stability.risk_score).toFixed(2)})</p>
      <p>${stability.explanation || ""}</p>
      ${stability.phase_distance != null ? `<p class="hint">${t("stab.distance")}: ${Number(stability.phase_distance).toFixed(2)}</p>` : ""}
      ${lims ? `<details><summary>${t("stab.limitations")}</summary><ul class="hint">${lims}</ul></details>` : ""}
      <p class="hint">${stability.disclaimer || ""}</p>
    </div>`;
}

function hspPoint(hsp, color) {
  const scale = 3.2;
  const geo = new THREE.SphereGeometry(0.09, 16, 16);
  const mat = new THREE.MeshBasicMaterial({ color });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set((hsp.d - 18) * scale, (hsp.p - 8) * scale, (hsp.h - 14) * scale);
  return mesh;
}

function renderHspSphere(containerId, phases, center) {
  const el = $(containerId);
  if (!el || !window.THREE) return;
  el.classList.remove("hidden");
  el.innerHTML = "";
  const width = el.clientWidth || 600;
  const height = el.clientHeight || 320;
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 100);
  camera.position.set(0, 2.5, 9);
  camera.lookAt(0, 0, 0);
  const renderer = new THREE.WebGLRenderer({ antialias: true });
  renderer.setSize(width, height);
  el.appendChild(renderer.domElement);

  const grid = new THREE.GridHelper(8, 16, 0x888888, 0xcccccc);
  scene.add(grid);
  const sphereGeo = new THREE.SphereGeometry(3.5, 32, 32);
  const sphereMat = new THREE.MeshBasicMaterial({ color: 0x22d3ee, transparent: true, opacity: 0.08, wireframe: true });
  scene.add(new THREE.Mesh(sphereGeo, sphereMat));

  const palette = [0x22d3ee, 0xf59e0b, 0x8b5cf6, 0x10b981];
  Object.values(phases || {}).forEach((hsp, i) => scene.add(hspPoint(hsp, palette[i % palette.length])));
  if (center) scene.add(hspPoint(center, 0xef4444));

  let isDown = false, prevX = 0, prevY = 0, rotX = 0, rotY = 0;
  const group = new THREE.Group();
  scene.children.slice(2).forEach((c) => group.add(c));
  scene.add(group);

  el.onpointerdown = (e) => { isDown = true; prevX = e.clientX; prevY = e.clientY; };
  el.onpointerup = () => { isDown = false; };
  el.onpointermove = (e) => {
    if (!isDown) return;
    rotY += (e.clientX - prevX) * 0.01;
    rotX += (e.clientY - prevY) * 0.01;
    prevX = e.clientX;
    prevY = e.clientY;
    group.rotation.x = rotX;
    group.rotation.y = rotY;
  };

  state.hspScene = { renderer, scene, camera };
  const animate = () => {
    requestAnimationFrame(animate);
    if (!isDown) group.rotation.y += 0.003;
    renderer.render(scene, camera);
  };
  animate();
}

async function evaluate() {
  try {
    if (!state.formula.components.length) throw new Error("Add at least one component first.");
    const data = await api("/v1/evaluate", { method: "POST", body: JSON.stringify(formulaPayload()) });
    renderObservations(data.observations || []);
    renderStability(data.stability);
    if (data.stability?.phases) {
      renderHspSphere("hsp-3d", data.stability.phases);
      renderStabTab(data.stability);
    }
    showTab("mesa");
  } catch (err) {
    $("obs-panel").innerHTML = `<div class="obs sev-high">${err.message}</div>`;
  }
}

function renderStabTab(stability) {
  $("stab-out").innerHTML = `<pre class="mono">${escapeHtml(JSON.stringify(stability, null, 2))}</pre>`;
  renderHspSphere("stab-3d", stability.phases);
}

function escapeHtml(s) {
  return String(s).replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]));
}

async function generateReport() {
  try {
    const text = await api("/v1/report", { method: "POST", body: JSON.stringify(formulaPayload()) });
    $("report-out").textContent = text;
    showTab("relatorio");
  } catch (err) {
    $("report-out").textContent = `Erro: ${err.message}`;
    showTab("relatorio");
  }
}

function downloadReport() {
  const text = $("report-out").textContent || "";
  const blob = new Blob([text], { type: "text/markdown" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${(state.formula.name || "formula").replace(/\s+/g, "-")}-report.md`;
  a.click();
  URL.revokeObjectURL(a.href);
}

function buildWeightSliders() {
  const container = $("weight-sliders");
  container.innerHTML = "";
  ["cost", "stability", "efficacy", "rule_adherence"].forEach((key) => {
    const row = document.createElement("div");
    row.className = "slider-row";
    row.innerHTML = `<label for="w-${key}">${key}</label><input id="w-${key}" type="range" min="0" max="3" step="0.1" value="1" /><output id="wv-${key}">1.0</output>`;
    container.appendChild(row);
    row.querySelector("input").addEventListener("input", (e) => {
      row.querySelector("output").textContent = Number(e.target.value).toFixed(1);
    });
  });
}

async function runOptimize() {
  try {
    const base = formulaPayload();
    if (!base.components.length) throw new Error("Load a formula on the bench first.");
    const space = state.formula.components.map((c) => ({ inci: c.inci, pct_min: 0.1, pct_max: 40, phase: c.phase }));
    const weights = {};
    ["cost", "stability", "efficacy", "rule_adherence"].forEach((k) => { weights[k] = Number($(`w-${k}`).value); });
    const data = await api("/v1/optimize", {
      method: "POST",
      body: JSON.stringify({ formula: base, space, weights, n_trials: 40, seed: 42, top_n: 5 }),
    });
    $("opt-seed").textContent = `${t("opt.seed")} ${data.run.seed} | rules ${data.run.rules_version} | ingredients ${data.run.ingredients_version}`;
    const results = $("opt-results");
    results.innerHTML = "";
    (data.run.results || []).forEach((rec) => {
      const card = document.createElement("div");
      card.className = "card";
      const comps = rec.formula.components.map((c) => `${c.inci} ${c.pct}%`).join(" + ");
      card.innerHTML = `<strong>#${rec.rank}</strong> objective ${rec.objective.toFixed(3)} &middot; obs: ${rec.observations_count}<br/>
        <span class="hint">${escapeHtml(comps)}</span><br/>
        <span class="hint">${Object.entries(rec.scores).map(([k, v]) => `${k}: ${v.toFixed(2)}`).join(" | ")}</span>`;
      const btn = document.createElement("button");
      btn.className = "ghost";
      btn.textContent = t("opt.open");
      btn.addEventListener("click", () => {
        state.formula = { name: rec.formula.name, ph: rec.formula.ph, process: rec.formula.process, claim: rec.formula.claim, components: rec.formula.components };
        fillFormulaInputs();
        renderComponents();
        saveFormula();
        showTab("mesa");
      });
      card.appendChild(btn);
      results.appendChild(card);
    });
  } catch (err) {
    $("opt-results").innerHTML = `<div class="obs sev-high">${err.message}</div>`;
  }
}

function fillFormulaInputs() {
  $("f-name").value = state.formula.name || "";
  $("f-ph").value = state.formula.ph ?? "";
}

async function searchLibrary() {
  try {
    const q = $("lib-search").value.trim();
    const data = await api(`/v1/ingredients?q=${encodeURIComponent(q)}&limit=40`);
    const container = $("lib-results");
    container.innerHTML = `<p class="hint">${data.count} resultados (base v${data.version})</p>`;
    (data.items || []).forEach((ing) => {
      const card = document.createElement("div");
      card.className = "card";
      card.innerHTML = `<strong>${escapeHtml(ing.inci)}</strong> <span class="badge src-${ing.source}">${t(`lib.badge.${ing.source}`)}</span>
        <span class="badge">${escapeHtml(ing.category)}</span>
        <div class="hint">${escapeHtml(ing.notes || "")}</div>`;
      card.style.cursor = "pointer";
      card.addEventListener("click", () => openIngredient(ing.inci));
      container.appendChild(card);
    });
  } catch (err) {
    $("lib-results").innerHTML = `<div class="obs sev-high">${err.message}</div>`;
  }
}

async function openIngredient(inci) {
  const modal = $("ing-modal");
  $("ing-title").textContent = inci;
  $("ing-badges").innerHTML = "";
  $("ing-desc").innerHTML = "";
  $("ing-3d").innerHTML = "";
  modal.showModal();
  try {
    const ing = await api(`/v1/resolve?inci=${encodeURIComponent(inci)}&show_descriptors=true`);
    $("ing-badges").innerHTML = `<span class="badge src-${ing.source}">${t(`lib.badge.${ing.source}`)}</span>` +
      (ing.cosing ? `<span class="badge">COSING</span>` : "") +
      (ing.hlb != null ? `<span class="badge">HLB ~${ing.hlb}</span>` : "");
    const d = ing.descriptors;
    const rows = d
      ? Object.entries(d).map(([k, v]) => `<tr><td>${k}</td><td>${v ?? "-"}</td></tr>`).join("")
      : "";
    const expl = ing.descriptor_explanations || {};
    const explRows = Object.entries(expl).map(([k, v]) => `<tr><td>${k}</td><td>${escapeHtml(v)}</td></tr>`).join("");
    $("ing-desc").innerHTML = `
      <p class="hint">${escapeHtml(ing.notes || "")}</p>
      ${ing.smiles ? `<p class="hint mono">SMILES: ${escapeHtml(ing.smiles)}</p>` : ""}
      ${rows ? `<table><thead><tr><th>descriptor</th><th>value</th></tr></thead><tbody>${rows}</tbody></table>` : ""}
      ${explRows ? `<details><summary>o que cada descritor significa</summary><table><tbody>${explRows}</tbody></table></details>` : ""}`;
    renderMolecule3D(ing);
  } catch (err) {
    $("ing-desc").innerHTML = `<p class="warn">${err.message}</p>`;
  }
}

async function renderMolecule3D(ing) {
  const el = $("ing-3d");
  if (!ing.smiles || !window.$3Dmol) {
    el.innerHTML = `<p class="hint">3D indisponivel (sem SMILES ou CDN offline).</p>`;
    return;
  }
  try {
    const res = await fetch(`https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/smiles/${encodeURIComponent(ing.smiles)}/SDF?record_type=3d`);
    if (!res.ok) throw new Error("PubChem 3D SDF unavailable");
    const sdf = await res.text();
    el.innerHTML = "";
    const viewer = window.$3Dmol.createViewer(el, { backgroundColor: "white" });
    viewer.addModel(sdf, "sdf");
    viewer.setStyle({}, { stick: { radius: 0.15 }, sphere: { scale: 0.25 } });
    viewer.zoomTo();
    viewer.render();
    viewer.zoom(1.4);
  } catch (err) {
    el.innerHTML = `<p class="hint">Molecula 3D nao carregada (${escapeHtml(err.message)}); use o SMILES 2D na aba Observacoes.</p>`;
  }
}

async function runBenchmark(engine) {
  try {
    if (!state.formula.components.length) throw new Error("Load a formula on the bench first.");
    const data = await api(`/v1/benchmark?engine=${engine}`, { method: "POST", body: JSON.stringify(formulaPayload()) });
    if (engine === "openmix") {
      $("bench-out").textContent = [
        `engine: ${data.engine}`,
        `xenoblx observations: ${data.xenoblx_observations}`,
        `openmix round-trip observations: ${data.roundtrip_observations}`,
        `agreement: ${data.agreement}`,
        `only xenoblx: ${(data.only_xenoblx || []).join(", ") || "-"}`,
      ].join("\n");
    } else {
      $("bench-out").textContent = data.template + "\n\n" + JSON.stringify(data.xenoblx_observations, null, 2).slice(0, 3000);
    }
  } catch (err) {
    $("bench-out").textContent = `Erro: ${err.message}`;
  }
}

async function readBiosensor() {
  try {
    const rgb = $("bio-rgb").value.split(",").map((v) => Number(v.trim()));
    if (rgb.length !== 3 || rgb.some((v) => Number.isNaN(v))) throw new Error("RGB invalido. Use R,G,B (0-255).");
    const data = await api("/v1/biosensor", { method: "POST", body: JSON.stringify({ rgb, calibration: $("bio-cal").value }) });
    $("bio-out").innerHTML = `<div class="card">
      <strong>pH estimado: ${data.estimated_ph}</strong> &middot; confianca ${(data.confidence * 100).toFixed(0)}%
      <div class="hint">calibracao: ${data.calibration_id} (${data.substrate}) ${data.validated ? "validada" : "NAO validada"}</div>
      ${data.warning ? `<p class="warn">${data.warning}</p>` : ""}
    </div>`;
  } catch (err) {
    $("bio-out").innerHTML = `<div class="obs sev-high">${err.message}</div>`;
  }
}

function renderTreatments() {
  const container = $("hair-treatments");
  container.innerHTML = state.treatments
    .map((tr, i) => `<span class="treat">${tr.kind} @w${tr.week} x${tr.intensity} <button class="ghost" data-i="${i}">x</button></span>`)
    .join("");
  container.querySelectorAll("button").forEach((b) =>
    b.addEventListener("click", () => {
      state.treatments.splice(Number(b.dataset.i), 1);
      renderTreatments();
      saveFormula();
    })
  );
}

async function simulateHair() {
  try {
    const data = await api("/v1/hair", { method: "POST", body: JSON.stringify({ treatments: state.treatments }) });
    const f = data.fiber;
    const plan = data.reconstruction_plan.map((s) => `<li>w${s.week}: ${s.action} — ${s.rationale}</li>`).join("");
    $("hair-out").innerHTML = `<div class="card">
      <strong>${data.model}</strong>
      <p>integridade ${(f.integrity * 100).toFixed(0)}% &middot; porosidade ${(f.porosity * 100).toFixed(0)}% &middot; cuticula ${(f.cuticle_damage * 100).toFixed(0)}%</p>
      ${plan ? `<details open><summary>plano de reconstrucao</summary><ul>${plan}</ul></details>` : ""}
      <p class="hint">${data.disclaimer || ""}</p>
    </div>`;
  } catch (err) {
    $("hair-out").innerHTML = `<div class="obs sev-high">${err.message}</div>`;
  }
}

async function loadInciList() {
  try {
    const data = await api("/v1/ingredients?limit=500");
    $("inci-list").innerHTML = (data.items || []).map((i) => `<option value="${escapeHtml(i.inci)}"></option>`).join("");
  } catch {}
}

function loadExample() {
  state.formula = {
    name: "serum-niacinamide",
    ph: 5.5,
    process: "fase aque ate dissolver, resfriar e adicionar fase C",
    claim: "serum iluminador",
    components: [
      { inci: "Water", pct: 79.2, phase: "water", note: "" },
      { inci: "Niacinamide", pct: 5, phase: "active", note: "" },
      { inci: "Glycerin", pct: 5, phase: "water", note: "" },
      { inci: "Butylene Glycol", pct: 5, phase: "water", note: "" },
      { inci: "Tocopherol", pct: 0.8, phase: "oil", note: "" },
      { inci: "Phenoxyethanol", pct: 1, phase: "water", note: "" },
      { inci: "Xanthan Gum", pct: 0.3, phase: "water", note: "" },
      { inci: "Citric Acid", pct: 0.2, phase: "water", note: "" },
      { inci: "Panthenol", pct: 3.5, phase: "water", note: "" },
    ],
  };
  fillFormulaInputs();
  renderComponents();
  saveFormula();
}

function initTheme() {
  const saved = localStorage.getItem(LS_THEME);
  if (saved) document.documentElement.setAttribute("data-theme", saved);
  $("theme-toggle").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", cur);
    localStorage.setItem(LS_THEME, cur);
  });
}

function initShortcuts() {
  document.addEventListener("keydown", (e) => {
    if (e.ctrlKey && e.key.toLowerCase() === "s") {
      e.preventDefault();
      evaluate();
    }
    if (e.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
      e.preventDefault();
      if ($("tab-biblioteca").classList.contains("hidden")) showTab("biblioteca");
      $("lib-search").focus();
    }
  });
}

function initEvents() {
  $("f-name").addEventListener("input", (e) => { state.formula.name = e.target.value; saveFormula(); });
  $("f-ph").addEventListener("input", (e) => { state.formula.ph = e.target.value === "" ? null : Number(e.target.value); saveFormula(); });
  $("btn-evaluate").addEventListener("click", evaluate);
  $("btn-report").addEventListener("click", generateReport);
  $("btn-report2").addEventListener("click", generateReport);
  $("btn-download-report").addEventListener("click", downloadReport);
  $("btn-load-example").addEventListener("click", loadExample);
  $("btn-add").addEventListener("click", () => {
    const inci = $("add-inci").value.trim();
    const pct = Number($("add-pct").value);
    if (!inci || !(pct > 0)) return;
    state.formula.components.push({ inci, pct, phase: $("add-phase").value, note: "" });
    $("add-inci").value = "";
    $("add-pct").value = "";
    renderComponents();
    saveFormula();
  });
  $("btn-search").addEventListener("click", searchLibrary);
  $("lib-search").addEventListener("keydown", (e) => { if (e.key === "Enter") searchLibrary(); });
  $("btn-optimize").addEventListener("click", runOptimize);
  $("btn-bench-openmix").addEventListener("click", () => runBenchmark("openmix"));
  $("btn-bench-skintwin").addEventListener("click", () => runBenchmark("skintwin"));
  $("btn-bio").addEventListener("click", readBiosensor);
  $("btn-hair-add").addEventListener("click", () => {
    const week = Number($("hair-week").value || 0);
    const intensity = Number($("hair-int").value || 1);
    state.treatments.push({ kind: $("hair-kind").value, week, intensity, product: "" });
    renderTreatments();
    saveFormula();
  });
  $("btn-hair-sim").addEventListener("click", simulateHair);
  $("ing-close").addEventListener("click", () => $("ing-modal").close());
  $("lang-toggle").addEventListener("click", () => {
    state.lang = state.lang === "pt-BR" ? "en-US" : "pt-BR";
    localStorage.setItem(LS_LANG, state.lang);
    applyI18n();
  });
  $("btn-bench-openmix").textContent = t("bench2.openmix");
  $("btn-bench-skintwin").textContent = t("bench2.skintwin");
  $("btn-bio").textContent = t("bio.read");
}

function initPwa() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
}

function init() {
  initTheme();
  loadFormula();
  buildTabs();
  applyI18n();
  buildWeightSliders();
  initEvents();
  fillFormulaInputs();
  renderComponents();
  renderTreatments();
  loadInciList();
  initShortcuts();
  initPwa();
}

init();
