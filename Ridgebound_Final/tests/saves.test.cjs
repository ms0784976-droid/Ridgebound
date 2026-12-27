'use strict';
// Run from the project root with node --test tests/saves.test.cjs
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');
const source = readFileSync(join(__dirname, '..', 'js', 'saves.js'), 'utf8');

// Separate page contexts can share the same persistent map, just like a reload.
function page(disk = new Map(), options = {}) {
  const context = {
    fleet: [{ id: 'a' }, { id: 'b' }, { id: 'c' }],
    regions: [{ id: 'forest' }, { id: 'ridge' }],
    missions: [{ id: 'supply', mapId: 'forest' }, { id: 'rescue', mapId: 'ridge' }],
    get localStorage() {
      if (options.blocked) throw new Error('Access denied');
      return {
        getItem: (key) => disk.get(key) ?? null,
        setItem(key, value) {
          if (options.full) throw new Error('Quota exceeded');
          disk.set(key, String(value));
        },
        removeItem: (key) => disk.delete(key),
      };
    },
  };
  return vm.runInNewContext(source + '\nsaves', context);
}

function journey(overrides = {}) {
  return {
    name: 'رحلة الوادي', convoy: ['a', null, null], mapId: 'forest', missionId: 'supply',
    playSeconds: 0, unlocked: ['a', 'b', 'c'], progress: 0, ...overrides,
  };
}

test('five empty slots, persisted independently across reloads', () => {
  const disk = new Map([['ridgebound.menu.1', 'preferences']]);
  const db = page(disk);
  assert.equal(db.available(), true);
  assert.deepEqual([...db.list()], [null, null, null, null, null]);
  assert.equal(disk.size, 1);
  for (let i = 0; i < db.count; i++) db.write(i, journey({ name: 'Trip ' + i }));
  const reopened = page(disk);
  const slot = reopened.read(1);
  assert.equal(slot.name, 'Trip 1');
  assert.equal(slot.version, 1);
  assert.ok(slot.updatedAt > 0);
  assert.deepEqual([...slot.convoy], ['a', null, null]);
  reopened.remove(1, slot.revision);
  assert.equal(db.read(1), null);
  assert.equal(db.read(4).name, 'Trip 4');
  assert.equal(disk.get('ridgebound.menu.1'), 'preferences');
});

test('updates preserve positions, decimal seconds and localized names', () => {
  const db = page();
  const first = db.write(0, journey({ convoy: ['b', null, 'a'] }));
  assert.deepEqual([...db.read(0).convoy], ['b', null, 'a']);
  first.convoy[1] = 'c';
  first.playSeconds = 4.8;
  first.untrusted = 5;
  const updated = db.write(0, first, first.revision);
  assert.notEqual(updated.revision, first.revision);
  assert.equal(updated.untrusted, undefined);
  assert.equal(db.read(0).name, 'رحلة الوادي');
  assert.equal(db.read(0).playSeconds, 4.8);
  assert.deepEqual([...db.read(0).convoy], ['b', 'c', 'a']);
});

test('another tab changing or deleting a trip prevents stale writes and deletes', () => {
  const disk = new Map();
  const a = page(disk), b = page(disk);
  const first = a.write(2, journey());
  assert.throws(() => b.write(2, journey()), { code: 'conflict' });
  const second = b.write(2, journey({ playSeconds: 11 }), first.revision);
  assert.throws(() => a.write(2, journey(), first.revision), { code: 'conflict' });
  assert.throws(() => a.remove(2, first.revision), { code: 'conflict' });
  assert.equal(a.read(2).playSeconds, 11);
  b.remove(2, second.revision);
  assert.throws(() => a.write(2, journey(), second.revision), { code: 'conflict' });
  assert.equal(a.read(2), null);
});

test('invalid catalog references, duplicate vehicles and malformed fields are refused', () => {
  const db = page();
  for (const fields of [
    { convoy: ['a', 'a', null] }, { convoy: [null, 'a', null] }, { convoy: [] },
    { convoy: ['a', 'b', 'c', 'd'] }, { convoy: ['a', , 'b'] }, { convoy: ['x', null, null] },
    { unlocked: ['b'] }, { unlocked: ['a', 'a'] }, { unlocked: ['a', 'x'] },
    { missionId: 'rescue' }, { missionId: 'unknown' }, { mapId: 'unknown' },
    { playSeconds: -1 }, { playSeconds: Infinity }, { progress: NaN }, { progress: 101 },
    { name: '  ' }, { name: 'A'.repeat(65) },
  ]) assert.throws(() => db.write(0, journey(fields)), { code: 'invalid' });
  for (const i of [-1, 5, 1.5, '0']) {
    assert.throws(() => db.write(i, journey()), { code: 'invalid' });
    assert.throws(() => db.remove(i, null), { code: 'invalid' });
  }
  assert.equal(db.read(0), null);
});

test('unreadable and incompatible records require explicit deletion', () => {
  const disk = new Map();
  const db = page(disk);
  const first = db.write(0, journey());
  const key = 'ridgebound.save.1';
  for (const raw of [
    '{', 'null', JSON.stringify({ ...first, version: 2 }),
    JSON.stringify({ ...first, missionId: 'removed' }),
    JSON.stringify({ ...first, updatedAt: -1 }),
  ]) {
    disk.set(key, raw);
    const slot = db.read(0);
    assert.equal(slot.invalid, true);
    assert.throws(() => db.write(0, journey(), slot.revision), { code: 'invalid' });
    assert.equal(disk.get(key), raw);
    disk.set(key, raw + ' ');
    assert.throws(() => db.remove(0, slot.revision), { code: 'conflict' });
    db.remove(0, db.read(0).revision);
    assert.equal(db.read(0), null);
  }
});

test('blocked storage cannot report a successful save or deletion', () => {
  const db = page(new Map(), { blocked: true });
  assert.equal(db.available(), false);
  assert.deepEqual([...db.list()], [null, null, null, null, null]);
  assert.throws(() => db.write(0, journey()), { code: 'storage' });
  assert.throws(() => db.remove(0, 'any'), { code: 'storage' });
});

test('a quota failure preserves previous data and permits freeing space', () => {
  const disk = new Map();
  const slot = page(disk).write(0, journey());
  const db = page(disk, { full: true });
  assert.equal(db.available(), false);
  assert.throws(() => db.write(0, journey({ playSeconds: 42 }), slot.revision), { code: 'storage' });
  assert.equal(db.read(0).playSeconds, 0);
  db.remove(0, slot.revision);
  assert.equal(db.read(0), null);
});
