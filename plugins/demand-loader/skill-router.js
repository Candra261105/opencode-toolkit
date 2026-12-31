// Local, metadata-only ranking. Never evaluate skill bodies, prompts or remote data.
const stop = new Set(("a an the and or to of for in on with is are be this that it " +
  "i me my you your use using please help make create need want can all any " +
  "saya aku kamu anda yang dan atau di ke dari untuk dengan ini itu bisa agar " +
  "buat membuat tolong bantu tambahkan gunakan menggunakan seluruh semua skill skills " +
  "perintah prompt apakah saja juga ingin mau supaya secara lebih").split(/\s+/));

const aliases = {
  animasi: ["animation", "animate", "motion"],
  gerakan: ["animation", "motion"], efek: ["effect", "vfx"],
  pukulan: ["punch", "combat"], es: ["ice", "frost"],
  progresi: ["progression"], ekonomi: ["economy", "balance"],
  game: ["gameplay"], galat: ["error", "debug"],
  kode: ["code", "coding"], program: ["code"],
  desain: ["design"], tampilan: ["design", "ui"],
  antarmuka: ["interface", "ui"], situs: ["website", "web"],
  website: ["web", "frontend"], responsif: ["responsive"],
  aksesibilitas: ["accessibility"], pengujian: ["test", "testing"],
  uji: ["test"], tes: ["test"], keamanan: ["security", "secure"],
  gambar: ["image"], foto: ["photo", "image"],
  suara: ["audio", "voice"], musik: ["music"],
  rekaman: ["recording"], potong: ["trim", "edit"],
  sunting: ["edit"], terjemah: ["translate"], terjemahkan: ["translate"],
  dokumen: ["document"], tabel: ["table", "spreadsheet"],
  presentasi: ["presentation", "slides"], basisdata: ["database", "sql"],
  riset: ["research"], cari: ["search"], pencarian: ["search"],
  lambat: ["performance"], cepat: ["performance"], optimasi: ["optimization", "performance"],
  latar: ["background"], penelusuran: ["search"], thumbnail: ["thumbnail"],
};
const broad = new Set(["game", "design", "animation", "animate", "web",
  "code", "motion", "search", "data", "fix"]);

export function tokens(value) {
  return String(value ?? "").normalize("NFKD").replace(/[\u0300-\u036f]/g, "")
    .toLowerCase().match(/[a-z0-9]+/g)?.filter(word => word.length > 1 && !stop.has(word))
    .map(word => word.length > 5 && word.endsWith("s") && !word.endsWith("ss") ? word.slice(0, -1) : word) ?? [];
}

export function buildIndex(items) {
  const docs = [];
  const df = new Map();
  for (const item of items) {
    if (item.kind && item.kind !== "skills") continue;
    if (typeof item.id !== "string" || !/^[a-zA-Z0-9][a-zA-Z0-9._/-]{0,199}$/.test(item.id)) continue;
    if (item.autoinvoke === false) continue;
    const name = new Set(tokens(item.id));
    const words = new Set([...name, ...tokens(String(item.description ?? "").slice(0, 4096))]);
    for (const word of words) df.set(word, (df.get(word) ?? 0) + 1);
    docs.push({ id: item.id, name, words });
  }
  return { docs, df };
}

export function rankSkills(index, text, { limit = 6, minScore = 3, relative = 0.52 } = {}) {
  if (!Number.isInteger(limit) || limit < 1 || limit > 20) throw new Error("Invalid routing limit");
  const brief = String(text ?? "").slice(0, 24000);
  const raw = tokens(brief);
  const mode = /\b(?:tanpa|jangan(?: gunakan| pakai)?|without|do not use)\s+[@/]?100x\b/i.test(brief)
    ? null : brief.match(/\b100x(?:-[a-z]+)?\b/i)?.[0].toLowerCase();
  const adaptive = !mode && !/^\s*(?:apa|jelaskan|what|explain|kenapa|mengapa|how|bagaimana)\b/i.test(brief)
    && !/\b(?:jangan|don't|do not|tanpa)\b/i.test(brief)
    && /\b(?:fix|debug|perbaiki|atasi|betulkan|buat(?:kan)?|bangun|build|create|tambah(?:kan)?|implement(?:asikan)?|add)\b[^.!?\n]{0,100}\b(?:bug|error|crash|regresi|fitur|feature|aplikasi|app|website|api|endpoint|login|checkout|kode|code|gagal|rusak)\b/i.test(brief);
  const query = new Map(raw.map(word => [word, 1]));
  for (const word of raw) {
    for (const alias of aliases[word] ?? []) {
      for (const token of tokens(alias)) query.set(token, Math.max(query.get(token) ?? 0, 0.65));
    }
  }
  const web = raw.some(w => ["web", "website", "html", "css", "react", "frontend"].includes(w));
  const roblox = raw.some(w => ["roblox", "r15", "r6", "luau", "rojo", "naag", "intelfy"].includes(w));
  const rows = [];
  for (const doc of index.docs) {
    if (/^100x(?:-|$)/.test(doc.id) && doc.id !== (mode ?? (adaptive ? "100x" : ""))) continue;
    if (web && !roblox && /^(roblox-|intelfy-|virality-)/.test(doc.id)) continue;
    let score = 0;
    const matched = [];
    for (const [word, weight] of query) {
      if (!doc.words.has(word)) continue;
      const idf = Math.log(1 + (index.docs.length + 1) / ((index.df.get(word) ?? 0) + 1));
      score += idf * weight * (doc.name.has(word) ? 2.6 : 1) * (broad.has(word) ? 0.5 : 1);
      matched.push(word);
    }
    if (roblox && !doc.words.has("roblox") && !/^(intelfy-|virality-)/.test(doc.id)) score *= 0.4;
    if (mode === doc.id) score = Math.max(score, 5);
    if (doc.id === "100x" && adaptive) {
      score = Math.max(score, 5);
      matched.push("coding-intent");
    }
    if (score >= minScore) rows.push({ id: doc.id, score: Math.round(score * 100) / 100, matched });
  }
  rows.sort((a, b) => b.score - a.score || a.id.localeCompare(b.id));
  const threshold = Math.max(minScore, (rows[0]?.score ?? 0) * relative);
  const preferred = rows.find(row => row.id === (mode ?? (adaptive ? "100x" : "")));
  const ranked = rows.filter(row => row.score >= threshold && row !== preferred);
  if (preferred) ranked.splice(mode ? 0 : Math.min(1, limit - 1), 0, preferred);
  return ranked.slice(0, limit);
}
