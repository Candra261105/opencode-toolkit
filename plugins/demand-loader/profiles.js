export const profiles = {
  coding: {
    mcp: ["context7", "serena"],
    skills: ["clean-code", "test-driven-development", "verification-before-completion", "secure-build"],
    agents: ["lean-coder", "code-reviewer", "tester", "small-model-build"],
    tools: ["subagent"],
  },
  debug: {
    mcp: ["bughunter"],
    skills: ["bug-hunter", "systematic-debugging"],
    agents: ["debugger", "bug-hunter", "bug-fixer"],
    tools: ["subagent"],
  },
  security: {
    mcp: ["appsec"],
    skills: ["secure-build", "reviewing-security"],
    agents: ["secure-build-review", "security-auditor"],
    tools: ["subagent"],
  },
  web: {
    mcp: ["exa", "fetch"],
    skills: ["web-search"],
    agents: ["deep-research", "source-checker"],
    tools: ["websearch", "subagent"],
  },
  browser: {
    mcp: ["playwright"],
    skills: ["playwright-cli", "testing-webapps"],
    agents: ["tester"],
    tools: ["subagent"],
  },
  data: {
    mcp: ["toolbox"],
    skills: ["toolbox-first", "xlsx", "file-conversion"],
    agents: ["tool-operator"],
    tools: ["subagent"],
  },
  docs: {
    mcp: ["markitdown", "toolbox"],
    skills: ["docx", "pptx", "toolbox-first"],
    agents: ["document-specialist"],
    tools: ["subagent"],
  },
  pdf: {
    mcp: ["pdf"],
    skills: ["processing-pdf"],
    agents: ["document-specialist"],
    tools: ["subagent"],
  },
  audio: {
    mcp: ["audio"],
    skills: ["media-toolkit"],
    agents: ["media-producer"],
    tools: ["subagent"],
  },
  voice: {
    mcp: ["edge-tts"],
    skills: ["media-toolkit"],
    agents: ["media-producer"],
    tools: ["subagent"],
  },
  research: {
    mcp: ["arxiv", "scholar"],
    skills: [],
    agents: ["ai-researcher", "research-analyst"],
    tools: ["subagent"],
  },
  finance: {
    mcp: ["yahoo-finance"],
    skills: ["trading-risk"],
    agents: ["trading-analyst", "risk-manager"],
    tools: ["subagent"],
  },
  exchange: {
    mcp: ["ccxt"],
    skills: ["trading-risk"],
    agents: ["trading-analyst"],
    tools: ["subagent"],
  },
  trading: {
    mcp: [],
    skills: ["quant-backtest", "trading-risk", "smc-price-action", "mt5-backtest-report", "risk-metrics-calculation"],
    agents: ["quant-analyst", "trading-analyst", "risk-manager"],
    tools: ["subagent"],
  },
  database: {
    mcp: ["sqlite"],
    skills: ["sql-database"],
    agents: [],
    tools: [],
  },
  threeD: {
    mcp: ["sculta"],
    skills: ["3dviz-pro-max", "threejs-3d"],
    agents: ["threejs-3d", "3d-artist"],
    tools: ["subagent"],
  },
  bob: {
    mcp: [],
    skills: ["bob"],
    agents: [],
    tools: [],
  },
  bobEdit: {mcp: ["bob"], skills: ["bob"], agents: [], tools: []},
  image: {
    mcp: [],
    skills: ["media-toolkit"],
    agents: ["media-producer"],
    tools: ["generate_image", "subagent"],
  },
  video: {
    mcp: [],
    skills: ["media-toolkit"],
    agents: ["media-producer"],
    tools: ["generate_video", "subagent"],
  },
  motion: {
    mcp: [],
    skills: [
      "motion-video-studio", "cinetic-studio", "cinetic",
      "openmotion", "openmotion-director", "openmotion-production",
      "openmotion-template-to-video", "openmotion-recreate",
      "openmotion-video-to-template", "openmotion-media",
      "openmotion-design", "openmotion-game",
      "media-toolkit", "gsap-core", "gsap-timeline", "threejs-3d", "review-animations",
    ],
    agents: ["motion-video-director", "media-producer"],
    tools: ["generate_image", "generate_video", "subagent"],
  },
};

const rules = {
  coding: /\b(kode|coding|bug|debug|refactor|python|javascript|typescript|rust|program|skrip|script|api)\b/i,
  debug: /\b(bug|debug|error|crash|regresi)\b/i,
  security: /\b(keamanan|security|secrets|audit|otorisasi)\b/i,
  web: /\b(riset web|cari.*web|search.*web|berita|browsing)\b/i,
  browser: /\b(playwright|screenshot|uji.*browser|otomasi.*browser)\b/i,
  data: /\b(csv|xlsx|konversi|ocr|batch)\b/i,
  docs: /\b(docx|pptx|powerpoint|dokumen word|presentasi)\b/i,
  pdf: /\bpdf\b/i,
  audio: /\b(audio|mp3|wav|transkrip)\b/i,
  voice: /\b(tts|text.to.speech|bacakan|suara sintetis)\b/i,
  research: /\b(arxiv|scholar|paper ilmiah|makalah ilmiah)\b/i,
  finance: /\b(saham|yahoo.finance|harga emas|xauusd)\b/i,
  exchange: /\b(ccxt|crypto|kripto|exchange)\b/i,
  trading: /\b(forex|smc|smart money|order ?block|fvg|fair value gap|backtest|walk-forward|prop firm|price action|market structure|bos|choch|xauusd|quant)\b/i,
  database: /\b(sqlite|database|basis data)\b/i,
  threeD: /\b(sculta|three\.?js|model 3d|objek 3d)\b/i,
  bob: /\b(bob|cetak 3d|3d print(?:ing)?|dudukan (?:hp|ponsel)|render produk|model glb|file stl|aset glb|ekspor fbx)\b|\.pipe\b/i,
  bobEdit: /^(?=[\s\S]*(?:\bbob\b|\.pipe\b|\bcetak 3d\b|\bmodel glb\b))(?=[\s\S]*\b(?:mcp|iteratif|berulang|berkali-kali|revisi bertahap|edit berulang|interactive)\b)/i,
  image: /\b(gambar|poster|image|ilustrasi)\b/i,
  video: /\b(buat video|generate video|create video)\b/i,
  motion: /\b(cinetic|openmotion|open motion|remotion|motion graphics|motion design|motion|film|storyboard|story board|kinetic typography|video promosi|video iklan|video profile|company profile|launch film|reels|shorts|animasi web|web video|hyperframes|motion\.md)\b/i,
};

export function chooseProfiles(text) {
  if (typeof text !== "string") return [];
  const input = text.slice(0, 8192);
  if (/\b(jangan|tidak perlu|do not|don't)\b/i.test(input)) return [];
  const action = /\b(buat|ubah|perbaiki|baca|ambil|cari|uji|analisis|konversi|pasang|kerjakan|create|build|fix|read|search|test|analyze)\b/i.test(input);
  const bobAction = action || /\b(buatkan|edit|revisi|render|ekspor|export|cek|gunakan)\b/i.test(input);
  return Object.keys(profiles).filter(name => {
    if (name === "bob" || name === "bobEdit") {
      return bobAction && rules[name].test(input) && (name !== "bobEdit" || !/\b(tanpa mcp|cli saja|without mcp)\b/i.test(input));
    }
    if (name === "threeD" && rules.bob.test(input) && !/\b(sculta|three\.?js)\b/i.test(input)) return false;
    return action && rules[name].test(input);
  });
}

export function capabilities(names) {
  const result = { mcp: [], skills: [], agents: [], tools: [] };
  for (const name of names) {
    if (!Object.hasOwn(profiles, name)) throw new Error("Unknown profile");
    for (const key of Object.keys(result)) result[key].push(...profiles[name][key]);
  }
  for (const key of Object.keys(result)) result[key] = [...new Set(result[key])].sort();
  return result;
}
