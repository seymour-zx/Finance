import { execSync } from 'child_process';
import fs from 'fs';

function readXlsx(path) {
  const opt = { stdio: ['ignore', 'pipe', 'ignore'], maxBuffer: 64 * 1024 * 1024 };
  let ss = '';
  try { ss = execSync(`unzip -p "${path}" xl/sharedStrings.xml`, opt).toString(); } catch { ss = ''; }
  const strings = [...ss.matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m => {
    let s = '';
    for (const t of m[1].matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)) s += t[1];
    return s.replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&#10;/g, '\n');
  });
  const wb = execSync(`unzip -p "${path}" xl/workbook.xml`, opt).toString();
  const sheets = [...wb.matchAll(/<sheet\s+name="([^"]+)"[^>]*r:id="([^"]+)"/g)].map(m => ({ name: m[1], rid: m[2] }));
  const rels = execSync(`unzip -p "${path}" xl/_rels/workbook.xml.rels`, opt).toString();
  const relMap = {};
  for (const m of rels.matchAll(/<Relationship\s+Id="([^"]+)"[^>]*Target="([^"]+)"/g)) relMap[m[1]] = m[2];
  const out = {};
  for (const sh of sheets) {
    let target = relMap[sh.rid] || '';
    if (target.startsWith('/')) target = target.slice(1);
    else if (!target.startsWith('xl/')) target = 'xl/' + target;
    const sx = execSync(`unzip -p "${path}" ${target}`, opt).toString();
    const rows = {};
    for (const rm of sx.matchAll(/<row\s+r="(\d+)"[^>]*>([\s\S]*?)<\/row>/g)) {
      const rn = parseInt(rm[1]);
      const cells = {};
      for (const cm of rm[2].matchAll(/<c\s+r="([A-Z]+\d+)"([^>]*?)(?:\/>|>([\s\S]*?)<\/c>)/g)) {
        const ref = cm[1], attrs = cm[2] || '', body = cm[3] || '';
        const t = (attrs.match(/t="([^"]*)"/) || [])[1];
        const v = (body.match(/<v>([\s\S]*?)<\/v>/) || [])[1];
        let val = '';
        if (t === 's' && v !== undefined) val = strings[parseInt(v)] || '';
        else if (t === 'inlineStr') { let s = ''; for (const x of body.matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)) s += x[1]; val = s; }
        else if (v !== undefined) val = v;
        const col = ref.match(/^[A-Z]+/)[0];
        if (val !== '') cells[col] = val;
      }
      rows[rn] = cells;
    }
    out[sh.name] = rows;
  }
  return out;
}

const [file] = process.argv.slice(2);
const data = readXlsx(file);
console.log(JSON.stringify(data, null, 0));
