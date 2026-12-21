import { capabilities } from "./profiles.js";

export function createState({ idleMs = 120000, now = Date.now, maxSessions = 128, resolve = capabilities } = {}) {
  const sessions = new Map();
  if (!Number.isFinite(idleMs) || idleMs < 1) throw new Error("Invalid idle timeout");

  function request(id, names, options = {}) {
    if (typeof id !== "string" || !id || id.length > 200) throw new Error("Invalid session");
    if (!Array.isArray(names) || names.length > 32) throw new Error("Invalid profiles");
    resolve(names);
    const old = sessions.get(id);
    if (!old && sessions.size >= maxSessions) throw new Error("Session capacity reached");
    const keep = old && (old.busy || old.hold) ? old.profiles : [];
    const manual = [...new Set([...(old?.manual ?? []), ...(options.manual ? names : [])])];
    sessions.set(id, {
      profiles: [...new Set([...keep, ...manual, ...names])].sort(),
      manual,
      busy: true,
      lastBusyAt: now(),
      hold: options.hold ?? old?.hold ?? false,
      release: false,
      idleAt: null,
    });
  }

  function idle(id) {
    const session = sessions.get(id);
    if (!session) return;
    if (session.release) {
      sessions.delete(id);
      return;
    }
    session.busy = false;
    session.idleAt = now();
  }

  function busy(id) {
    const session = sessions.get(id);
    if (session) {
      session.busy = true;
      session.lastBusyAt = now();
      session.idleAt = null;
    }
  }

  function release(id) {
    const session = sessions.get(id);
    if (!session) return;
    if (session.busy) session.release = true;
    else sessions.delete(id);
  }

  function sweep() {
    let changed = false;
    for (const [id, session] of sessions) {
      if (!session.busy && !session.hold && now() - session.idleAt >= idleMs) {
        sessions.delete(id);
        changed = true;
      }
    }
    return changed;
  }

  function union() {
    return [...new Set([...sessions.values()].flatMap(session => session.profiles))].sort();
  }

  function view(id) {
    const session = sessions.get(id);
    return {
      profiles: [...(session?.profiles ?? [])],
      busy: session?.busy ?? false,
      hold: session?.hold ?? false,
      releasePending: session?.release ?? false,
      lastBusyAt: session?.lastBusyAt ?? null,
      sessions: sessions.size,
    };
  }

  return { request, idle, busy, release, sweep, union, view, has: id => sessions.has(id) };
}
