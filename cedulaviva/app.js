const LS_STATE = "cedulaviva-state-v1";
const LS_VOTES = "cedulaviva-votes-v1";
const LS_THEME = "cedulaviva-theme";
const LS_LANG = "cedulaviva-lang";

const FIELDS = ["name", "enrollment", "course", "institution", "valid", "observations", "photo", "signature"];

const DEMANDS = [
  { id: "moradia", pt: "Auxilio moradia universitaria para estudantes de baixa renda", en: "University housing aid for low-income students", source: "PNAES / Decreto 7.234/2010", tag: "permanencia" },
  { id: "ru", pt: "Restaurante universitario com tarifa social e cardapio aberto", en: "University restaurant with social pricing and open menu", source: "PNAES", tag: "alimentacao" },
  { id: "transporte", pt: "Auxilio transporte e passe livre intermunicipal estudantil", en: "Transport aid and intercity student free pass", source: "Legislacao estadual de passe livre", tag: "transporte" },
  { id: "meia-entrada", pt: "Meia-entrada efetiva em cultura, esporte e lazer", en: "Effective half-price entry in culture, sport and leisure", source: "Lei 12.933/2013", tag: "direitos" },
  { id: "id-jovem", pt: "Ampliacao do ID Jovem: cadastro simples e divulgacao nos campus", en: "ID Jovem expansion: simple registration and campus outreach", source: "ID Jovem / Lei 12.852/2013", tag: "direitos" },
  { id: "saude-mental", pt: "Atencao psicologica e psiquiatrica com escala ampliada nos campus", en: "Psychological and psychiatric care with extended schedule on campus", source: "PNAES", tag: "saude" },
  { id: "creche", pt: "Creche e apoio a estudantes pais e maes", en: "Daycare and support for student parents", source: "PNAES", tag: "permanencia" },
  { id: "acessibilidade", pt: "Acessibilidade arquitetonica, digital e em materiais didaticos", en: "Architectural, digital and learning-material accessibility", source: "Lei Brasileira de Inclusao (13.146/2015)", tag: "acessibilidade" },
  { id: "cotas", pt: "Cumprimento e monitoramento publico da Lei de Cotas", en: "Compliance and public monitoring of the Quota Law", source: "Lei 12.711/2012", tag: "direitos" },
  { id: "bolsa-permanencia", pt: "Bolsa permanencia para graduandos em vulnerabilidade", en: "Permanence scholarship for undergraduates in vulnerability", source: "PROIES / PNAES", tag: "permanencia" },
  { id: "conectividade", pt: "Internet digna, laboratorios abertos e emprestimo de equipamentos", en: "Decent internet, open labs and equipment lending", source: "PNAES", tag: "infraestrutura" },
  { id: "materiais", pt: "Materiais didaticos, biblioteca com horario estendido e acervo digital", en: "Learning materials, extended-hours library and digital collection", source: "PNAES", tag: "infraestrutura" },
];

const DEFAULT_STATE = {
  name: "",
  enrollment: "",
  course: "",
  institution: "",
  valid: "",
  observations: "",
  photo: "",
  signature: "",
  version: 1,
};

const I18N = {
  "pt-BR": {
    "tagline": "cedula estudantil digital auditavel",
    "nav.cedula": "Cedula", "nav.modificacoes": "Modificacoes", "nav.comunidade": "Comunidade", "nav.config": "Configuracoes",
    "cedula.title": "Sua cedula em 3D", "cedula.hint": "Arraste para rotacionar, clique em virar para o verso. A foto atualiza em menos de 15s com um unico botao.",
    "cedula.photoEmpty": "foto", "cedula.rulesTitle": "Regras de uso", "cedula.signatureTitle": "Assinatura",
    "cedula.observationsTitle": "Observacoes (alergias/condicoes)", "cedula.editTitle": "Editar dados",
    "cedula.saveHint": "Cada salvamento cria uma versao no historico auditavel.",
    "field.name": "Nome", "field.enrollment": "Matricula", "field.course": "Curso",
    "field.institution": "Instituicao", "field.validUntil": "Valido ate", "field.observations": "Observacoes (alergias/condicoes)",
    "action.save": "Salvar (nova versao)", "action.updatePhoto": "Atualizar foto", "action.camera": "Camera",
    "action.flip": "Virar carta", "action.clearSignature": "Limpar assinatura",
    "action.share": "Compartilhar link", "action.print": "Imprimir",
    "action.export": "Exportar JSON", "action.import": "Importar JSON", "action.clear": "Apagar todos os dados",
    "action.restore": "restaurar",
    "mods.title": "Historico de modificacoes", "mods.hint": "Cada alteracao vira uma versao com diff campo a campo. Restaurar aplica o valor anterior e cria uma nova versao — nada e apagado.",
    "mods.empty": "Nenhuma alteracao ainda. Edite a cedula para criar a primeira versao.",
    "mods.changed": "campos alterados", "mods.field": "Campo", "mods.before": "Antes", "mods.after": "Depois",
    "comm.title": "Mural de demandas da comunidade", "comm.hint": "Apoie as pautas coletivas. Voto local e anonimo por padrao (LGPD: nada sai do dispositivo).",
    "comm.anon": "Votar como anonimo (padrao)", "comm.deferred": "Integracoes institucionais (API da universidade, gov.br/ID Jovem, mural geolocalizado, export de pauta em PDF para DCE/CA, notificacoes push, modo assembleia e timeline de conquistas) estao mapeadas na matriz USABILITY.md do Xenoblx como fases seguintes.",
    "comm.vote": "apoiar", "comm.supported": "apoiado",
    "conf.title": "Configuracoes", "conf.lgpd": "LGPD: todos os dados (foto, assinatura, observacoes) ficam apenas neste dispositivo, em localStorage. Nenhum servidor recebe dados. O link de compartilhamento codifica os dados na propria URL — envie somente para quem voce confia.",
    "conf.offline": "Offline-first: manifest + service worker permitem instalar como app e abrir sem internet.",
    "camera.title": "Capturar foto", "camera.capture": "Capturar", "camera.close": "Fechar",
    "camera.hint": "A foto e comprimida para 256px antes de salvar (menos de 15 segundos).",
    "footer": "CedulaViva — dados no dispositivo (LGPD). Design preto e branco; unico acento: logo em ciano #22d3ee.",
    "share.copied": "Link copiado para a area de transferencia.",
    "share.prompt": "Este link contem uma cedula compartilhada. Importar os dados?",
    "imported": "Dados importados.",
    "cleared": "Dados apagados.",
  },
  "en-US": {
    "tagline": "auditable digital student card",
    "nav.cedula": "Card", "nav.modificacoes": "Changes", "nav.comunidade": "Community", "nav.config": "Settings",
    "cedula.title": "Your card in 3D", "cedula.hint": "Drag to rotate, click flip for the back. The photo updates in under 15s with a single button.",
    "cedula.photoEmpty": "photo", "cedula.rulesTitle": "Usage rules", "cedula.signatureTitle": "Signature",
    "cedula.observationsTitle": "Observations (allergies/conditions)", "cedula.editTitle": "Edit data",
    "cedula.saveHint": "Every save creates a version in the audit history.",
    "field.name": "Name", "field.enrollment": "Enrollment", "field.course": "Course",
    "field.institution": "Institution", "field.validUntil": "Valid until", "field.observations": "Observations (allergies/conditions)",
    "action.save": "Save (new version)", "action.updatePhoto": "Update photo", "action.camera": "Camera",
    "action.flip": "Flip card", "action.clearSignature": "Clear signature",
    "action.share": "Share link", "action.print": "Print",
    "action.export": "Export JSON", "action.import": "Import JSON", "action.clear": "Erase all data",
    "action.restore": "restore",
    "mods.title": "Change history", "mods.hint": "Every change becomes a version with a field-by-field diff. Restoring applies the previous value and creates a new version — nothing is erased.",
    "mods.empty": "No changes yet. Edit the card to create the first version.",
    "mods.changed": "changed fields", "mods.field": "Field", "mods.before": "Before", "mods.after": "After",
    "comm.title": "Community demands board", "comm.hint": "Support the collective demands. Voting is local and anonymous by default (LGPD: nothing leaves the device).",
    "comm.anon": "Vote as anonymous (default)", "comm.deferred": "Institutional integrations (university API, gov.br/ID Jovem, geolocated board, PDF demand export for student unions, push notifications, assembly mode and achievements timeline) are mapped in the Xenoblx USABILITY.md matrix as next phases.",
    "comm.vote": "support", "comm.supported": "supported",
    "conf.title": "Settings", "conf.lgpd": "LGPD: all data (photo, signature, observations) stays on this device in localStorage. No server receives data. The share link encodes data in the URL itself — send only to people you trust.",
    "conf.offline": "Offline-first: manifest + service worker allow installing as an app and opening without internet.",
    "camera.title": "Capture photo", "camera.capture": "Capture", "camera.close": "Close",
    "camera.hint": "The photo is compressed to 256px before saving (under 15 seconds).",
    "footer": "CedulaViva — data stays on device (LGPD). Black and white design; single accent: cyan #22d3ee logo.",
    "share.copied": "Link copied to clipboard.",
    "share.prompt": "This link contains a shared card. Import the data?",
    "imported": "Data imported.",
    "cleared": "Data erased.",
  },
};

const state = {
  lang: localStorage.getItem(LS_LANG) || "pt-BR",
  data: loadState(),
  votes: loadVotes(),
  rotX: 0,
  rotY: 0,
  flipped: false,
  dragging: false,
};

const $ = (id) => document.getElementById(id);

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N["pt-BR"][key] || key;
}

function loadState() {
  try {
    const raw = localStorage.getItem(LS_STATE);
    if (!raw) return { ...DEFAULT_STATE, versions: [] };
    const parsed = JSON.parse(raw);
    return { ...DEFAULT_STATE, versions: [], ...parsed };
  } catch {
    return { ...DEFAULT_STATE, versions: [] };
  }
}

function loadVotes() {
  try {
    return JSON.parse(localStorage.getItem(LS_VOTES) || "{}");
  } catch {
    return {};
  }
}

function persist() {
  localStorage.setItem(LS_STATE, JSON.stringify(state.data));
  localStorage.setItem(LS_VOTES, JSON.stringify(state.votes));
}

function applyI18n() {
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    el.textContent = t(el.getAttribute("data-i18n"));
  });
  document.documentElement.lang = state.lang;
  $("lang-toggle").textContent = state.lang;
}

const TABS = ["cedula", "modificacoes", "comunidade", "config"];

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
  showTab("cedula");
}

function showTab(tab) {
  document.querySelectorAll("main .tab").forEach((s) => s.classList.add("hidden"));
  $(`tab-${tab}`).classList.remove("hidden");
  document.querySelectorAll("#tabs button").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
  if (tab === "modificacoes") renderVersions();
  if (tab === "comunidade") renderDemands();
}

function fv(field) {
  return state.data[field] || "";
}

function renderCard() {
  $("v-name").textContent = fv("name") || "—";
  $("v-enrollment").textContent = fv("enrollment") || "—";
  $("v-course").textContent = fv("course") || "—";
  $("v-institution").textContent = fv("institution") || "—";
  $("v-valid").textContent = fv("valid") || "—";
  $("v-observations").textContent = fv("observations") || "—";
  $("badge-version").textContent = `v${state.data.version}`;
  const slot = $("photo-slot");
  if (state.data.photo) {
    slot.classList.remove("photo-empty");
    slot.classList.add("photo");
    slot.innerHTML = `<img class="photo" style="width:100%;height:100%;border:none" alt="foto do estudante" src="${state.data.photo}" />`;
  } else {
    slot.className = "photo-empty";
    slot.textContent = t("cedula.photoEmpty");
  }
  renderRules();
  drawQr();
}

function renderRules() {
  const rules = state.lang === "pt-BR"
    ? [
        "Porte obrigatorio na instituicao e eventos academicos",
        "Uso pessoal e intransferivel",
        "Apresentar a inspecao sempre que solicitado",
        "Perda ou furto: registrar nova versao com data",
        "Validade conforme campo Valido ate",
      ]
    : [
        "Mandatory on campus and academic events",
        "Personal and non-transferable",
        "Present whenever requested for inspection",
        "Loss or theft: register a new version with date",
        "Validity as per the Valid until field",
      ];
  const list = $("rules-list");
  list.innerHTML = "";
  rules.forEach((r) => {
    const li = document.createElement("li");
    li.textContent = r;
    list.appendChild(li);
  });
}

function fnv1a(str) {
  let h = 0x811c9dc5;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 0x01000193) >>> 0;
  }
  return h >>> 0;
}

function drawQrFallback(container, content) {
  const canvas = document.createElement("canvas");
  const size = 21;
  canvas.width = size * 3;
  canvas.height = size * 3;
  const ctx = canvas.getContext("2d");
  const fg = document.documentElement.getAttribute("data-theme") === "dark" ? "#ffffff" : "#000000";
  ctx.fillStyle = "transparent";
  ctx.fillRect(0, 0, canvas.width, canvas.height);
  ctx.fillStyle = fg;
  let seed = fnv1a(content);
  for (let y = 0; y < size; y++) {
    for (let x = 0; x < size; x++) {
      seed = Math.imul(seed ^ (x * 73856093) ^ (y * 19349663), 0x01000193) >>> 0;
      const corner = (x < 7 && y < 7) || (x >= size - 7 && y < 7) || (x < 7 && y >= size - 7);
      const on = corner
        ? ((x < 5 && y < 5 && (x !== 1 || y !== 1)) || (x >= size - 5 && y < 5 && (x !== size - 2 || y !== 1)) || (x < 5 && y >= size - 5 && (x !== 1 || y !== size - 2)))
        : ((seed >>> 8) & 1) === 1;
      if (on) ctx.fillRect(x * 3, y * 3, 3, 3);
    }
  }
  container.innerHTML = "";
  container.appendChild(canvas);
  container.title = "identificador offline deterministico";
}

function drawQr() {
  const slot = $("qr-slot");
  const content = JSON.stringify({
    id: state.data.enrollment || "sem-matricula",
    n: state.data.name || "",
    v: state.data.version,
  });
  try {
    if (window.QRCode) {
      slot.innerHTML = "";
      slot.title = "QR verificavel";
      new window.QRCode(slot, { text: content, width: 64, height: 64, correctLevel: window.QRCode.CorrectLevel ? window.QRCode.CorrectLevel.L : undefined, colorDark: "#000000", colorLight: "#ffffff" });
      return;
    }
  } catch {}
  drawQrFallback(slot, content);
}

function applyTransform() {
  const card = $("card3d");
  card.classList.toggle("flipped", state.flipped);
  const baseY = state.flipped ? 180 : 0;
  card.style.transform = `rotateY(${baseY + state.rotY}deg) rotateX(${state.rotX}deg)`;
}

function init3d() {
  const card = $("card3d");
  const scene = $("scene");
  let px = 0, py = 0;
  card.addEventListener("pointerdown", (e) => {
    state.dragging = true;
    px = e.clientX;
    py = e.clientY;
    card.classList.add("dragging");
    card.setPointerCapture(e.pointerId);
  });
  card.addEventListener("pointermove", (e) => {
    if (state.dragging) {
      state.rotY += (e.clientX - px) * 0.5;
      state.rotX = Math.max(-60, Math.min(60, state.rotX - (e.clientY - py) * 0.5));
      px = e.clientX;
      py = e.clientY;
      applyTransform();
    }
    const rect = scene.getBoundingClientRect();
    const mx = ((e.clientX - rect.left) / rect.width) * 100;
    const my = ((e.clientY - rect.top) / rect.height) * 100;
    scene.style.setProperty("--mx", `${mx}%`);
    scene.style.setProperty("--my", `${my}%`);
    scene.style.setProperty("--shine", "0.45");
  });
  const endDrag = () => {
    state.dragging = false;
    card.classList.remove("dragging");
    scene.style.setProperty("--shine", "0.25");
  };
  card.addEventListener("pointerup", endDrag);
  card.addEventListener("pointercancel", endDrag);
  card.addEventListener("pointerleave", () => scene.style.setProperty("--shine", "0.25"));
  applyTransform();
}

function compressImage(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const canvas = document.createElement("canvas");
        canvas.width = 256;
        canvas.height = 256;
        const ctx = canvas.getContext("2d");
        const side = Math.min(img.width, img.height);
        const sx = (img.width - side) / 2;
        const sy = (img.height - side) / 2;
        ctx.drawImage(img, sx, sy, side, side, 0, 0, 256, 256);
        resolve(canvas.toDataURL("image/jpeg", 0.82));
      };
      img.onerror = reject;
      img.src = reader.result;
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function snapshot() {
  const snap = {};
  FIELDS.forEach((f) => { snap[f] = state.data[f] ?? ""; });
  return snap;
}

function pushVersion(changes) {
  state.data.version = (state.data.version || 1) + 1;
  state.data.versions = state.data.versions || [];
  state.data.versions.push({
    n: state.data.version,
    ts: new Date().toISOString(),
    changes,
    snapshot: snapshot(),
  });
  persist();
  renderCard();
  fillForm();
}

function diffChanges(prev, next) {
  const changes = [];
  FIELDS.forEach((f) => {
    const before = prev[f] ?? "";
    const after = next[f] ?? "";
    if (before !== after) changes.push({ field: f, before, after });
  });
  return changes;
}

function saveEdits(e) {
  e.preventDefault();
  const prev = snapshot();
  ["name", "enrollment", "course", "institution", "valid", "observations"].forEach((f) => {
    state.data[f] = $(`e-${f}`).value.trim();
  });
  const changes = diffChanges(prev, snapshot());
  if (changes.length) pushVersion(changes);
  fillForm();
}

function fieldLabel(field) {
  const map = {
    name: "field.name", enrollment: "field.enrollment", course: "field.course",
    institution: "field.institution", valid: "field.validUntil", observations: "field.observations",
    photo: "cedula.photoEmpty", signature: "cedula.signatureTitle",
  };
  return t(map[field] || field);
}

function describe(value) {
  if (!value) return "—";
  if (value.startsWith("data:image")) return "[foto]";
  if (value.startsWith("data:")) return "[assinatura]";
  return value;
}

function renderVersions() {
  const container = $("versions-list");
  container.innerHTML = "";
  const versions = state.data.versions || [];
  if (!versions.length) {
    container.innerHTML = `<p class="hint">${t("mods.empty")}</p>`;
    return;
  }
  [...versions].reverse().forEach((ver) => {
    const card = document.createElement("div");
    card.className = "card version";
    const date = new Date(ver.ts).toLocaleString(state.lang);
    const rows = ver.changes
      .map((c) => `<tr><td>${fieldLabel(c.field)}</td><td class="before">${escapeHtml(describe(c.before))}</td><td class="after">${escapeHtml(describe(c.after))}</td></tr>`)
      .join("");
    card.innerHTML = `<strong>v${ver.n}</strong> <span class="hint">${date} — ${ver.changes.length} ${t("mods.changed")}</span>
      <table class="diff"><thead><tr><th>${t("mods.field")}</th><th>${t("mods.before")}</th><th>${t("mods.after")}</th></tr></thead><tbody>${rows}</tbody></table>`;
    const btnRow = document.createElement("div");
    btnRow.className = "row";
    ver.changes.forEach((c) => {
      const btn = document.createElement("button");
      btn.className = "ghost";
      btn.textContent = `${t("action.restore")}: ${fieldLabel(c.field)}`;
      btn.addEventListener("click", () => {
        const prev = snapshot();
        state.data[c.field] = c.before;
        const changes = diffChanges(prev, snapshot());
        if (changes.length) pushVersion(changes);
        renderVersions();
      });
      btnRow.appendChild(btn);
    });
    card.appendChild(btnRow);
    container.appendChild(card);
  });
}

function renderDemands() {
  const container = $("demands-list");
  container.innerHTML = "";
  DEMANDS.forEach((d) => {
    const votes = state.votes[d.id] || 0;
    const div = document.createElement("div");
    div.className = "demand";
    div.innerHTML = `<div class="votes"><strong>${votes}</strong><button data-id="${d.id}">${votes ? t("comm.supported") : t("comm.vote")}</button></div>
      <div><h3>${escapeHtml(state.lang === "pt-BR" ? d.pt : d.en)}</h3>
      <span class="tag-chip">${d.tag}</span><span class="src">${d.source}</span></div>`;
    div.querySelector("button").addEventListener("click", () => {
      state.votes[d.id] = votes ? 0 : 1;
      persist();
      renderDemands();
    });
    container.appendChild(div);
  });
}

function fillForm() {
  ["name", "enrollment", "course", "institution", "valid", "observations"].forEach((f) => {
    $(`e-${f}`).value = state.data[f] || "";
  });
}

function drawSignature() {
  const canvas = $("sig-canvas");
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (state.data.signature) {
    const img = new Image();
    img.onload = () => ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    img.src = state.data.signature;
  }
}

function initSignature() {
  const canvas = $("sig-canvas");
  const ctx = canvas.getContext("2d");
  let drawing = false;
  const pos = (e) => {
    const rect = canvas.getBoundingClientRect();
    return [((e.clientX - rect.left) / rect.width) * canvas.width, ((e.clientY - rect.top) / rect.height) * canvas.height];
  };
  canvas.addEventListener("pointerdown", (e) => {
    drawing = true;
    ctx.beginPath();
    ctx.moveTo(...pos(e));
  });
  canvas.addEventListener("pointermove", (e) => {
    if (!drawing) return;
    const color = document.documentElement.getAttribute("data-theme") === "dark" ? "#ffffff" : "#000000";
    ctx.strokeStyle = color;
    ctx.lineWidth = 2;
    ctx.lineCap = "round";
    ctx.lineTo(...pos(e));
    ctx.stroke();
  });
  const stop = () => {
    if (!drawing) return;
    drawing = false;
    const prev = snapshot();
    state.data.signature = canvas.toDataURL("image/png");
    const changes = diffChanges(prev, snapshot());
    if (changes.length) pushVersion(changes);
  };
  canvas.addEventListener("pointerup", stop);
  canvas.addEventListener("pointerleave", stop);
  $("btn-sign-clear").addEventListener("click", () => {
    const prev = snapshot();
    state.data.signature = "";
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    const changes = diffChanges(prev, snapshot());
    if (changes.length) pushVersion(changes);
  });
}

function b64urlEncode(obj) {
  const json = JSON.stringify(obj);
  const bytes = new TextEncoder().encode(json);
  let bin = "";
  bytes.forEach((b) => { bin += String.fromCharCode(b); });
  return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}

function b64urlDecode(str) {
  const pad = str.replace(/-/g, "+").replace(/_/g, "/");
  const bin = atob(pad + "=".repeat((4 - (pad.length % 4)) % 4));
  const bytes = Uint8Array.from(bin, (c) => c.charCodeAt(0));
  return JSON.parse(new TextDecoder().decode(bytes));
}

async function shareLink() {
  const payload = b64urlEncode({ data: state.data, votes: state.votes });
  const url = `${location.origin}${location.pathname}#${payload}`;
  try {
    await navigator.clipboard.writeText(url);
    flash(t("share.copied"));
  } catch {
    location.hash = payload;
    flash(t("share.copied"));
  }
}

function checkHashImport() {
  if (!location.hash || location.hash.length < 10) return;
  try {
    const payload = b64urlDecode(location.hash.slice(1));
    if (payload && payload.data && confirm(t("share.prompt"))) {
      state.data = { ...DEFAULT_STATE, ...payload.data };
      state.votes = payload.votes || {};
      persist();
      renderCard();
      fillForm();
      drawSignature();
    }
  } catch {}
  history.replaceState(null, "", location.pathname);
}

function flash(message) {
  const el = document.createElement("div");
  el.className = "card";
  el.style.position = "fixed";
  el.style.bottom = "16px";
  el.style.right = "16px";
  el.style.zIndex = "99";
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

function exportJson() {
  const blob = new Blob([JSON.stringify({ data: state.data, votes: state.votes }, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "cedulaviva.json";
  a.click();
  URL.revokeObjectURL(a.href);
}

function importJson(file) {
  const reader = new FileReader();
  reader.onload = () => {
    try {
      const parsed = JSON.parse(reader.result);
      state.data = { ...DEFAULT_STATE, ...parsed.data };
      state.votes = parsed.votes || {};
      persist();
      renderCard();
      fillForm();
      drawSignature();
      flash(t("imported"));
    } catch {
      flash("JSON invalido");
    }
  };
  reader.readAsText(file);
}

function initPhoto() {
  $("btn-photo").addEventListener("click", () => $("photo-input").click());
  $("photo-input").addEventListener("change", async (e) => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const dataUrl = await compressImage(file);
    const prev = snapshot();
    state.data.photo = dataUrl;
    const changes = diffChanges(prev, snapshot());
    pushVersion(changes);
  });
}

async function initCamera() {
  const dialog = $("camera-dialog");
  const video = $("camera-video");
  let stream = null;
  try {
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: "user", width: 640 } });
    video.srcObject = stream;
    dialog.showModal();
    $("btn-capture").onclick = () => {
      const canvas = document.createElement("canvas");
      canvas.width = 256;
      canvas.height = 256;
      const side = Math.min(video.videoWidth, video.videoHeight);
      const ctx = canvas.getContext("2d");
      ctx.drawImage(video, (video.videoWidth - side) / 2, (video.videoHeight - side) / 2, side, side, 0, 0, 256, 256);
      const prev = snapshot();
      state.data.photo = canvas.toDataURL("image/jpeg", 0.82);
      const changes = diffChanges(prev, snapshot());
      pushVersion(changes);
      stream.getTracks().forEach((tr) => tr.stop());
      dialog.close();
    };
    $("btn-camera-close").onclick = () => {
      stream.getTracks().forEach((tr) => tr.stop());
      dialog.close();
    };
  } catch {
    $("photo-input").click();
  }
}

function initEvents() {
  $("edit-form").addEventListener("submit", saveEdits);
  initPhoto();
  $("btn-camera").addEventListener("click", initCamera);
  $("btn-flip").addEventListener("click", () => {
    state.flipped = !state.flipped;
    applyTransform();
  });
  $("btn-share").addEventListener("click", shareLink);
  $("btn-print").addEventListener("click", () => window.print());
  $("btn-export").addEventListener("click", exportJson);
  $("btn-import").addEventListener("click", () => $("import-input").click());
  $("import-input").addEventListener("change", (e) => {
    if (e.target.files && e.target.files[0]) importJson(e.target.files[0]);
  });
  $("btn-clear").addEventListener("click", () => {
    localStorage.removeItem(LS_STATE);
    localStorage.removeItem(LS_VOTES);
    state.data = { ...DEFAULT_STATE, versions: [] };
    state.votes = {};
    renderCard();
    fillForm();
    drawSignature();
    flash(t("cleared"));
  });
  $("theme-toggle").addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", cur);
    localStorage.setItem(LS_THEME, cur);
    renderCard();
    drawSignature();
  });
  $("lang-toggle").addEventListener("click", () => {
    state.lang = state.lang === "pt-BR" ? "en-US" : "pt-BR";
    localStorage.setItem(LS_LANG, state.lang);
    applyI18n();
    renderCard();
    if (!$("tab-comunidade").classList.contains("hidden")) renderDemands();
    if (!$("tab-modificacoes").classList.contains("hidden")) renderVersions();
  });
}

function escapeHtml(s) {
  return String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
}

function initPwa() {
  if ("serviceWorker" in navigator) {
    navigator.serviceWorker.register("sw.js").catch(() => {});
  }
}

function init() {
  const savedTheme = localStorage.getItem(LS_THEME);
  if (savedTheme) document.documentElement.setAttribute("data-theme", savedTheme);
  buildTabs();
  applyI18n();
  fillForm();
  renderCard();
  drawSignature();
  init3d();
  initSignature();
  initEvents();
  checkHashImport();
  initPwa();
}

init();
