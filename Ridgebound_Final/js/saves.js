'use strict';
// Slot indices are zero-based. Keep one independently replaceable record per slot.
// The menu only needs the five methods below when replacing this adapter in UE.
const saves = (() => {
  const count = 5;
  const version = 1;
  const prefix = 'ridgebound.save.';

  /** Report errors without coupling storage to UI text or locale. */
  function fail(code) {
    throw Object.assign(new Error(code), { code });
  }

  /** Keep the storage key stable across schema versions. */
  function key(index) {
    if (!Number.isInteger(index) || index < 0 || index >= count) fail('invalid');
    return prefix + (index + 1);
  }

  /** Contain browser policy and quota exceptions, including access to the getter. */
  function storage(method, ...args) {
    try {
      return localStorage[method](...args);
    } catch {
      fail('storage');
    }
  }

  /** Probe separately from reads so full storage still permits loading and deletion. */
  function available() {
    const probe = prefix + 'probe.' + Math.random().toString(36).slice(2);
    try {
      storage('setItem', probe, '1');
      storage('removeItem', probe);
      return true;
    } catch {
      return false;
    }
  }

  /** Validate references and copy only the serializable journey fields. */
  function journey(data) {
    if (!data || typeof data.name !== 'string') return null;
    const name = data.name.trim();
    const { mapId, missionId, playSeconds, progress } = data;
    if (
      !name || name.length > 64 ||
      !regions.some((region) => region.id === mapId) ||
      !missions.some((mission) => mission.id === missionId && mission.mapId === mapId) ||
      !Number.isFinite(playSeconds) || playSeconds < 0 || playSeconds > Number.MAX_SAFE_INTEGER ||
      !Number.isFinite(progress) || progress < 0 || progress > 100 ||
      !Array.isArray(data.convoy) || data.convoy.length !== 3 ||
      !Array.isArray(data.unlocked) || data.unlocked.length > fleet.length
    ) return null;

    const convoy = [...data.convoy];
    const unlocked = [...data.unlocked];
    const occupied = convoy.filter((id) => id !== null);
    if (
      convoy[0] == null ||
      new Set(occupied).size !== occupied.length ||
      new Set(unlocked).size !== unlocked.length ||
      !unlocked.every((id) => fleet.some((vehicle) => vehicle.id === id)) ||
      !occupied.every((id) => unlocked.includes(id))
    ) return null;
    return { name, convoy, mapId, missionId, playSeconds, unlocked, progress };
  }

  /** Return a deletion token for an unreadable slot. Never substitute an empty slot. */
  function decode(raw) {
    if (raw === null) return null;
    let data;
    try {
      data = JSON.parse(raw);
    } catch {
      data = null;
    }
    if (
      data?.version === version &&
      Number.isSafeInteger(data.updatedAt) && data.updatedAt > 0 && data.updatedAt <= 8640000000000000 &&
      typeof data.revision === 'string' && /^[a-z0-9]+-[a-z0-9]+$/.test(data.revision)
    ) {
      const fields = journey(data);
      if (fields) return { ...fields, version, updatedAt: data.updatedAt, revision: data.revision };
    }
    // Match the exact broken payload on deletion. The token is internal, never UI text.
    return { invalid: true, revision: 'invalid:' + raw };
  }

  /** Safe for rendering even when persistence is blocked by the browser. */
  function read(index) {
    const id = key(index);
    try {
      return decode(storage('getItem', id));
    } catch (error) {
      if (error.code === 'storage') return null;
      throw error;
    }
  }

  /** Fresh snapshots, in display order. No seeded progress. */
  function list() {
    return Array.from({ length: count }, (_, index) => read(index));
  }

  /** Reject stale snapshots before changing a slot. Revisions are opaque to callers. */
  function check(id, expectedRevision) {
    const current = decode(storage('getItem', id));
    if ((current?.revision ?? null) !== expectedRevision) fail('conflict');
    return current;
  }

  /** Create with null, or update using the revision returned by the previous operation. */
  function write(index, record, expectedRevision = null) {
    const id = key(index);
    const fields = journey(record);
    if (!fields || check(id, expectedRevision)?.invalid) fail('invalid');
    const updatedAt = Date.now();
    const revision = updatedAt.toString(36) + '-' + Math.random().toString(36).slice(2).padEnd(10, '0');
    const next = { ...fields, version, updatedAt, revision };
    storage('setItem', id, JSON.stringify(next));
    return next;
  }

  /** Delete only the record the player confirmed, including incompatible versions. */
  function remove(index, expectedRevision) {
    const id = key(index);
    if (!check(id, expectedRevision)) fail('conflict');
    storage('removeItem', id);
  }

  return Object.freeze({ count, list, read, write, remove, available });
})();
