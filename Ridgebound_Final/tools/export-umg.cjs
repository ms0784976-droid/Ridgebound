'use strict';
// Run with node tools/export-umg.cjs. The browser catalog is the source of truth.
const { mkdirSync, readFileSync, writeFileSync } = require('node:fs');
const { join } = require('node:path');
const vm = require('node:vm');
const project = join(__dirname, '..');
const output = join(project, 'UMG');

/** Evaluate the project's classic data scripts together with a blank profile. */
function loadCatalog() {
  const context = vm.createContext({ localStorage: { getItem: () => null } });
  for (const name of ['vehicles', 'regions', 'missions', 'catalog', 'icons']) {
    const filename = join(project, 'js', name + '.js');
    vm.runInContext(readFileSync(filename, 'utf8'), context, { filename, timeout: 2000 });
  }
  return vm.runInContext(
    '({ fleet, vehicleArt, regions, regionArt, difficultyNames, missions, labels, actions, pictograms, icon })',
    context
  );
}
const { fleet, vehicleArt, regions, regionArt, difficultyNames, missions, labels, actions, pictograms, icon } =
  loadCatalog();

/** Pair each translation with an explicit column rather than the current locale. */
function bilingual(field, pair) {
  if (!Array.isArray(pair) || pair.length !== 2 || [...pair].some(s => typeof s !== 'string' || !s.trim())) {
    throw new Error('Expected English and Arabic text in ' + field);
  }
  if (!field) return { English: pair[0], Arabic: pair[1] };
  return { [field + 'EN']: pair[0], [field + 'AR']: pair[1] };
}

/** Fail on missing or renamed row references before any files are replaced. */
function reference(rows, id) {
  if (!rows.some(row => row.id === id)) throw new Error('Missing row ' + id);
  return id;
}

/** Preserve the one-based index used by the shared difficulty labels. */
function difficulty(index) {
  if (!Number.isInteger(index) || !difficultyNames[index - 1]) throw new Error('Unknown difficulty ' + index);
  return index;
}

/** Return a shared label row, including control actions and difficulty names. */
function labelRow(name, pair) {
  return { Name: name, ...bilingual('', pair) };
}

/** Quote every cell for commas, nested quotes and multiline descriptions. */
function cell(value) {
  if (typeof value !== 'string' && !Number.isFinite(value)) throw new Error('Invalid CSV value ' + value);
  return '"' + String(value).replaceAll('"', '""') + '"';
}

/** Export a BOM and CRLF for bilingual text. The first column is the UE row name. */
function csv(name, rows) {
  if (!rows.length) throw new Error('No data for ' + name);
  const keys = new Set();
  const columns = Object.keys(rows[0]);
  const lines = [columns.map(cell).join(',')];
  for (const row of rows) {
    const key = row.Name.toLowerCase();
    if (!key || key === 'none' || keys.has(key)) throw new Error('Invalid or duplicate ' + name + ' key ' + key);
    keys.add(key);
    lines.push(columns.map(column => cell(row[column])).join(','));
  }
  return '\uFEFF' + lines.join('\r\n') + '\r\n';
}

/** Match the existing 128 px white brush masks and preserve the SVG view box. */
function svg(name) {
  if (!/^[a-zA-Z0-9_-]+$/.test(name)) throw new Error('Invalid icon name ' + name);
  return icon(name, 128)
    .replace('<svg ', '<svg xmlns="http://www.w3.org/2000/svg" ')
    .replaceAll('currentColor', '#ffffff') + '\n';
}

// Check asset paths and fields used by the shipped UI as well as the CSV references.
for (const asset of [...fleet.map(vehicleArt), ...regions.map(regionArt)]) {
  if (!require('node:fs').existsSync(join(project, asset))) throw new Error('Missing asset ' + asset);
}
for (const r of regions) {
  if (!pictograms[r.weather]) throw new Error('Missing weather icon ' + r.weather);
  if (r.timeRoute) reference(missions.filter(m => m.mapId === r.id),r.timeRoute);
}
for (const m of missions) {
  if (!labels[m.kind] || !m.recommended.length) throw new Error('Incomplete mission ' + m.id);
}

const tables = {
  DT_Vehicles: fleet.map(v => ({
    Name: v.id, DisplayName: v.name, ...bilingual('Class', v.type),
    Engine: v.engine, Drivetrain: v.drive, PowerHP: v.power, TorqueNm: v.torque,
    ClearanceMm: v.clearance, Backdrop: vehicleArt(v), ...bilingual('Description', v.description),
  })),
  DT_Regions: regions.map(r => ({
    Name: r.id, SceneVehicleId: reference(fleet, r.scene), ...bilingual('Region', r.place),
    ElevationM: r.altitude, TempC: r.temp, WeatherIcon: r.weather, ...bilingual('Forecast', r.forecast),
    ...bilingual('Terrain', r.ground), DistanceKm: r.distance, Difficulty: difficulty(r.difficulty),
    ...bilingual('Description', r.description), ...bilingual('Advisory', r.advisory), Backdrop: regionArt(r),
  })),
  DT_Missions: missions.map(m => ({
    Name: m.id, MapId: reference(regions, m.mapId), Kind: m.kind,
    ...bilingual('Title', m.title), ...bilingual('Description', m.description),
    Difficulty: difficulty(m.difficulty), DistanceKm: m.distance,
    // Zero means no time estimate or reward. Split the FString on "|" in Blueprint.
    DurationMin: m.duration ?? 0, Reward: m.reward ?? 0,
    RecommendedVehicleIds: m.recommended.map(id => reference(fleet, id)).join('|'),
  })),
  DT_MenuLabels: [
    ...Object.entries(labels).map(([id, pair]) => labelRow(id, pair)),
    ...actions.map(([id, en, ar]) => labelRow('Action_' + id, [en, ar])),
    ...difficultyNames.map((pair, i) => labelRow('Difficulty_' + (i + 1), pair)),
  ],
};

const files = [];
for (const [name, rows] of Object.entries(tables)) {
  files.push([join(output, 'Data', name + '.csv'), csv(name, rows)]);
}
for (const name of Object.keys(pictograms)) {
  files.push([join(output, 'Icons', 'T_Icon_' + name + '.svg'), svg(name)]);
}
for (const folder of ['Data', 'Icons']) mkdirSync(join(output, folder), { recursive: true });
for (const [filename, content] of files) writeFileSync(filename, content, 'utf8');
for (const [name, rows] of Object.entries(tables)) console.log(name, rows.length);
console.log('SVG icons', Object.keys(pictograms).length);
