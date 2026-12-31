import { profiles, chooseProfiles, capabilities } from "./profiles.js";
import { createState } from "./state.js";
import { buildIndex, rankSkills } from "./skill-router.js";

const coreAgents = ["build", "plan", "general", "explore", "compaction", "title", "summary"];
const optionalTools = new Set(["subagent", "websearch", "generate_image", "generate_video"]);
const hint = "[demand-loader] Mulai ringan. Gunakan demand action:catalog query untuk mencari skill/agent/MCP " +
  "mengaktifkan profil sesuai tugas, status, atau melepasnya. Izin existing tetap " +
  "berlaku. Pending/failed bukan berhasil. Gunakan hold:true untuk stream/job " +
  "server di luar giliran, lalu release setelah selesai. Skill terkait prompt dipilih " +
  "otomatis dari metadata; gunakan demand action:route query untuk kandidat tambahan. Plugin opsional yang " +
  "dimatikan dipulihkan lewat konfigurasi, bukan demand. Skill bukan bukti engine siap.";

export default {
  id: "demand-loader",
  async setup(ctx) {
    const idleMs = ctx.options?.idleMs ?? 120000;
    if (!Number.isFinite(idleMs) || idleMs < 1000 || idleMs > 3600000) {
      throw new Error("idleMs must be between 1000 and 3600000");
    }
    const managed = new Set(ctx.options?.managedMcp ?? []);
    if ([...managed].some(name => typeof name !== "string" || !/^[a-z0-9-]{1,64}$/.test(name))) {
      throw new Error("Invalid managed MCP ID");
    }
    managed.delete("tradingview");
    managed.delete("video-analyzer");
    const originalSkills = new Map();
    const autoSkillsMax = ctx.options?.autoSkillsMax ?? 6;
    if (!Number.isInteger(autoSkillsMax) || autoSkillsMax < 0 || autoSkillsMax > 12) {
      throw new Error("autoSkillsMax must be between 0 and 12");
    }
    let skillIndex = buildIndex([]);
    let indexSignature = "";
    const originalAgents = new Map();
    const catalog = new Map();
    const state = createState({ idleMs, resolve });
    const currentAgents = new Map();
    const registrations = [];
    const controller = new AbortController();
    let timer;
    let closed = false;
    let tail = Promise.resolve();
    let filterSkills, filterAgents;
    let catalogsBound = false;
    let signature = JSON.stringify({ profiles: [], agents: [] });

    function serial(action) {
      if (closed) return Promise.reject(new Error("Demand loader unloaded"));
      const next = tail.then(action);
      tail = next.catch(() => {});
      return next;
    }

    function resolve(names) {
      if (!Array.isArray(names)) throw new Error("Invalid profiles");
      const result = capabilities(names.filter(name => Object.hasOwn(profiles, name)));
      for (const name of names) {
        if (Object.hasOwn(profiles, name)) continue;
        const item = catalog.get(name);
        if (!item) throw new Error("Unknown profile or catalog ID");
        result[item.kind].push(item.id);
        if (item.kind === "agents") result.tools.push("subagent");
      }
      for (const key of Object.keys(result)) result[key] = [...new Set(result[key])].sort();
      return result;
    }

    function validateSelection(names) {
      if (!Array.isArray(names) || names.length > 32) throw new Error("Invalid profiles");
      resolve(names);
    }

    function remember(kind, item) {
      const prefix = kind === "skills" ? "skill" : "agent";
      catalog.set(`${prefix}/${item.id}`, {
        kind, id: item.id, description: (item.description ?? "").slice(0, 4096),
      });
    }

    function desired() {
      return resolve(state.union());
    }

    async function ensureCatalogs() {
      if (catalogsBound) return;
      const added = [];
      try {
        added.push(await ctx.skill.transform(filterSkills));
        added.push(await ctx.agent.transform(filterAgents));
      } catch (error) {
        await Promise.allSettled(added.map(r => r.dispose()));
        throw error;
      }
      registrations.push(...added);
      catalogsBound = true;
    }

    async function reconcile() {
      for (const id of currentAgents.keys()) if (!state.has(id)) currentAgents.delete(id);
      const next = JSON.stringify({ profiles: state.union(), agents: [...currentAgents.values()].sort() });
      if (signature === next) return;
      await ctx.mcp.reload();
      await ctx.skill.reload();
      await ctx.agent.reload();
      signature = next;
    }

    async function status(sessionID) {
      const response = await ctx.mcp.list();
      const servers = response.data ?? response;
      return {
        session: state.view(sessionID),
        selected: state.union(),
        mcp: servers.filter(server => managed.has(server.name)).map(server => ({
          name: server.name,
          state: server.status?.type ?? server.status?.status ?? "unknown",
        })),
        idleMs,
        routing: { indexedSkills: skillIndex.docs.length, maxAutoSkills: autoSkillsMax, matcher: "local metadata ID/EN" },
        limits: ["Optional plugins need config restore", "Visibility is not permission enforcement"],
      };
    }

    async function cleanup() {
      if (closed) return;
      closed = true;
      controller.abort();
      clearInterval(timer);
      await tail;
      const results = await Promise.allSettled([...registrations].reverse().map(r => r.dispose()));
      if (results.some(r => r.status === "rejected")) throw new Error("Demand loader cleanup failed");
    }

    try {
      registrations.push(await ctx.tool.transform(editor => {
        if (editor.get("demand")) throw new Error("Tool demand already exists");
        editor.add({
          name: "demand",
          description: "Open only existing capability profiles needed for this task; status/catalog/release. No installs or permission bypass.",
          options: { codemode: false },
          input: {
            type: "object",
            properties: {
              action: { type: "string", enum: ["status", "catalog", "route", "activate", "release", "all"] },
              profiles: { type: "array", items: { type: "string", minLength: 1, maxLength: 200 }, maxItems: 32 },
              query: { type: "string", maxLength: 200 },
              hold: { type: "boolean" },
            },
            required: ["action"],
            additionalProperties: false,
          },
          async execute(input, context) {
            await serial(ensureCatalogs);
            if (input.action === "route") {
              const matches = rankSkills(skillIndex, input.query ?? "", {
                limit: 12, minScore: 1, relative: 0,
              });
              return { content: JSON.stringify({
                indexed: skillIndex.docs.length, matches,
                note: "Kandidat metadata saja; belum dimuat/dijalankan. Pilih skill/<id> via activate bila relevan.",
              }) };
            }
            if (input.action === "catalog") {
              const query = String(input.query ?? "").slice(0, 200).toLowerCase();
              const matches = [...catalog].filter(([id, item]) =>
                `${id} ${item.description ?? ""}`.toLowerCase().includes(query),
              ).slice(0, 20).map(([id, item]) => ({ id, description: item.description }));
              return { content: JSON.stringify({ profiles, matches: matches.map(item => ({
                ...item, description: item.description.slice(0, 240),
              })), total: catalog.size }) };
            }
            if (input.action === "status") return { content: JSON.stringify(await status(context.sessionID)) };
            if (!["activate", "release", "all"].includes(input.action)) throw new Error("Unknown action");
            const names = input.action === "all" ? Object.keys(profiles) : (input.profiles ?? []);
            validateSelection(names);
            await ctx.permission.assert({
              sessionID: context.sessionID, agent: context.agent,
              source: { type: "tool", messageID: context.messageID, id: context.id },
              action: "demand.activate", resources: input.action === "release" ? ["release"] : names,
            });
            await serial(async () => {
              if (input.action === "release") state.release(context.sessionID);
              else state.request(context.sessionID, names, { hold: input.hold, manual: true });
              await reconcile();
            });
            return { content: JSON.stringify(await status(context.sessionID)) };
          },
        });
      }));
      registrations.push(await ctx.command.transform(editor => {
        editor.add({
          name: "hemat",
          description: "Kontrol tanpa panggilan model: status | aktif profil,... | tahan profil,... | lepas | semua",
          async execute({ sessionID, prompt }) {
            await serial(ensureCatalogs);
            const [action = "status", ...args] = prompt.text.trim().split(/\s+/).filter(Boolean);
            if (!["status", "aktif", "tahan", "lepas", "semua"].includes(action)) throw new Error("Unknown action");
            const names = action === "semua" ? Object.keys(profiles) : args.join(" ").split(/[,\s]+/).filter(Boolean);
            validateSelection(names);
            if (action !== "status") {
              await ctx.permission.assert({
                sessionID, action: "demand.activate", resources: action === "lepas" ? ["release"] : names,
              });
              await serial(async () => {
                const response = await ctx.session.get({ sessionID });
                const session = response.data ?? response;
                const lease = state.view(sessionID);
                const confirmedIdle = session.time.idle != null && session.time.idle > (lease.lastBusyAt ?? Infinity);
                const nativeBusy = session.time.busy != null &&
                  (session.time.idle == null || session.time.busy >= session.time.idle);
                const running = nativeBusy || (lease.busy && !confirmedIdle);
                if (!running) state.idle(sessionID);
                if (action === "lepas") state.release(sessionID);
                else {
                  state.request(sessionID, names, { hold: action === "tahan" ? true : undefined, manual: true });
                  if (!running) state.idle(sessionID);
                }
                await reconcile();
              });
            }
            await ctx.session.instructions.entry.put({
              sessionID, key: "demand-status", value: JSON.stringify(await status(sessionID)),
            });
          },
        });
      }));

      registrations.push(await ctx.mcp.transform(editor => {
        const wanted = new Set(desired().mcp);
        for (const [name] of editor.list()) {
          if (managed.has(name)) {
            catalog.set(`mcp/${name}`, { kind: "mcp", id: name, description: "Existing configured MCP" });
            editor.update(name, server => { server.disabled = !wanted.has(name); });
          }
        }
      }));
      filterSkills = editor => {
        const wanted = new Set(desired().skills);
        const current = editor.list();
        for (const skill of current) {
          remember("skills", skill);
          if (!originalSkills.has(skill.id)) originalSkills.set(skill.id, skill.autoinvoke !== false);
          editor.update(skill.id, draft => {
            draft.autoinvoke = originalSkills.get(skill.id) && wanted.has(skill.id);
          });
        }
        const metadata = current.filter(item => originalSkills.get(item.id) !== false)
          .map(item => ({ kind: "skills", id: item.id, description: item.description ?? "" }));
        const nextSignature = JSON.stringify(metadata);
        if (indexSignature !== nextSignature) {
          skillIndex = buildIndex(metadata);
          indexSignature = nextSignature;
        }
      };
      filterAgents = editor => {
        const wanted = new Set([...coreAgents, ...desired().agents, ...currentAgents.values()]);
        for (const agent of editor.list()) {
          remember("agents", agent);
          if (!originalAgents.has(agent.id)) originalAgents.set(agent.id, agent.hidden === true);
          editor.update(agent.id, draft => { draft.hidden = originalAgents.get(agent.id) || !wanted.has(agent.id); });
        }
      };
      registrations.push(await ctx.session.hook("prompt", async event => {
        await serial(ensureCatalogs);
        const selected = autoSkillsMax ? rankSkills(skillIndex, event.prompt.text, { limit: autoSkillsMax }) : [];
        const names = [...new Set([
          ...chooseProfiles(event.prompt.text),
          ...selected.map(item => `skill/${item.id}`),
        ])];
        if (names.length) {
          await ctx.permission.assert({
            sessionID: event.sessionID, action: "demand.activate", resources: names,
          });
        }
        await serial(async () => {
          await ensureCatalogs();
          state.request(event.sessionID, names);
          await reconcile();
        });
      }));
      registrations.push(await ctx.session.hook("context", event => serial(async () => {
        await ensureCatalogs();
        if (!state.has(event.sessionID)) state.request(event.sessionID, state.union());
        currentAgents.set(event.sessionID, event.agent);
        state.busy(event.sessionID);
        await reconcile();
        const allowed = resolve(state.view(event.sessionID).profiles);
        const wantedMcp = new Set(allowed.mcp);
        for (const name of Object.keys(event.tools)) {
          const server = [...managed].find(id => name.startsWith(id.replaceAll("-", "_") + "_"));
          if ((optionalTools.has(name) && !allowed.tools.includes(name)) || (server && !wantedMcp.has(server))) {
            delete event.tools[name];
          }
        }
        if (!event.system.some(part => part.type === "text" && part.text === hint)) {
          event.system.push({ type: "text", text: hint });
        }
        const picked = state.view(event.sessionID).profiles.filter(name => name.startsWith("skill/"));
        if (picked.length) {
          event.system.push({ type: "text", text:
            "[auto-skill-router] Skill kandidat aktif: " + picked.slice(0, 12).join(", ") +
            ". Muat petunjuk hanya yang relevan dan diizinkan instruksi aktif. Jangan jalankan semua " +
            "hanya karena terpilih. Pertahankan workflow proyek; izin dan larangan sistem tetap berlaku." });
        }
      })));

      timer = setInterval(() => {
        void serial(async () => { state.sweep(); await reconcile(); }).catch(() => {
          console.error("[demand-loader] Idle reconciliation failed; inspect resource status.");
        });
      }, Math.min(30000, idleMs));
      timer.unref?.();
      void (async () => {
        while (!controller.signal.aborted) {
          try {
            for await (const event of ctx.event.subscribe({ types: ["session.status"], signal: controller.signal })) {
              if ((event.location && event.location.directory !== ctx.location.directory) || !state.has(event.data.sessionID)) continue;
              try {
                await serial(async () => {
                  if (event.data.status.type === "idle") state.idle(event.data.sessionID);
                  else state.busy(event.data.sessionID);
                  await reconcile();
                });
              } catch {
                if (!controller.signal.aborted) console.error("[demand-loader] Event reconciliation failed; will retry.");
              }
            }
          } catch {
            if (!controller.signal.aborted) console.error("[demand-loader] Status stream disconnected; reconnecting.");
          }
          if (!controller.signal.aborted) {
            await new Promise(resolve => {
              function finish() {
                clearTimeout(retryTimer);
                controller.signal.removeEventListener("abort", finish);
                resolve();
              }
              const retryTimer = setTimeout(finish, 1000);
              controller.signal.addEventListener("abort", finish, { once: true });
              if (controller.signal.aborted) finish();
            });
          }
        }
      })();
      return cleanup;
    } catch (error) {
      await cleanup();
      throw error;
    }
  },
};
