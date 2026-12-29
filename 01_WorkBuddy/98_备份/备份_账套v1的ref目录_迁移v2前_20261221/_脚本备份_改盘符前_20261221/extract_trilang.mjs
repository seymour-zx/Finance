import fs from 'fs';
import { execSync } from 'child_process';

const REF = 'C:/Universal Space/Finance/04_科目与规则/.GY_泰国子公司财务全套_2025_v1_含COA·账务·报表·审计·结账_20261218.ref';
const F1 = 'C:/Universal Space/Finance/04_科目与规则/GY_泰国会计准则科目表COA_2025_v1_基于科目余额表_20261218.xlsx';
const F2 = 'C:/Universal Space/Finance/99_归档/启元新能源_财务套件TFRS_2026_v1.xlsx';

function cellParser(xlsxPath, sheetFile) {
  let ss = '';
  try { ss = execSync(`unzip -p "${xlsxPath}" xl/sharedStrings.xml`, { stdio: ['ignore','pipe','ignore'] }).toString(); } catch { ss = ''; }
  const sx = execSync(`unzip -p "${xlsxPath}" xl/worksheets/${sheetFile}`).toString();
  const strings = [...ss.matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m => {
    const t = m[1].match(/<t[^>]*>([\s\S]*?)<\/t>/);
    return t ? t[1].replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>') : '';
  });
  const cells = {};
  const re = /<c r="([A-Z]+\d+)"([^>]*)>([\s\S]*?)<\/c>|<c r="([A-Z]+\d+)"([^>]*)\/>/g;
  let m;
  while ((m = re.exec(sx)) !== null) {
    const ref = m[1] || m[4];
    const attrs = m[2] || m[5] || '';
    const body = m[3] || '';
    const t = (attrs.match(/t="([^"]*)"/) || [])[1];
    const v = (body.match(/<v>([\s\S]*?)<\/v>/) || [])[1];
    let val = '';
    if (t === 's' && v !== undefined) val = strings[parseInt(v)] || '';
    else {
      const it = body.match(/<t[^>]*>([\s\S]*?)<\/t>/);
      if (it) val = it[1].replace(/&amp;/g, '&').replace(/&lt;/g, '<').replace(/&gt;/g, '>');
      else if (v !== undefined) val = v;
    }
    cells[ref] = val;
  }
  return cells;
}

const hasThai = s => /[\u0E00-\u0E7F]/.test(s || '');

// ---- 文件2：TFRS套件 COA 38科目（sheet1）----
const c2 = cellParser(F2, 'sheet1.xml');
const th38 = [];
for (let r = 5; r <= 42; r++) {
  th38.push({
    code: c2['A' + r] || '',
    cn: c2['B' + r] || '',
    en: c2['C' + r] || '',
    th: c2['D' + r] || ''
  });
}
fs.writeFileSync(REF + '/th38.json', JSON.stringify(th38, null, 0));
console.log('th38 写出:', th38.length, '行; 泰文非空:', th38.filter(x => hasThai(x.th)).length);

// ---- 文件1：COA v1 副本 302行（sheet1）----
const c1 = cellParser(F1, 'sheet1.xml');
const map = {};
let rows302 = 0;
for (let r = 5; r <= 306; r++) {
  const cnCode = (c1['I' + r] || '').trim();
  if (!cnCode) continue;
  rows302++;
  const en = (c1['C' + r] || '').trim();
  const cn = (c1['D' + r] || '').trim();
  const ap = (c1['M' + r] || '').trim();
  if (!map[cnCode]) map[cnCode] = { en: [], cn: [], ap: [] };
  if (en && !map[cnCode].en.includes(en)) map[cnCode].en.push(en);
  if (cn && !map[cnCode].cn.includes(cn)) map[cnCode].cn.push(cn);
  if (ap && !map[cnCode].ap.includes(ap)) map[cnCode].ap.push(ap);
}
const coaMap = Object.keys(map).sort().map(k => ({
  code: k,
  en: map[k].en.join('；'),
  cn: map[k].cn.join('；'),
  ap: map[k].ap.join('；')
}));
fs.writeFileSync(REF + '/coa_map.json', JSON.stringify(coaMap, null, 0));
console.log('coaMap 写出:', coaMap.length, '个去重中国编码; 来源行数:', rows302);
const multi = coaMap.filter(x => x.en.includes('；') || x.cn.includes('；') || x.ap.includes('；'));
console.log('一对多(有合并值)编码数:', multi.length);
multi.slice(0, 15).forEach(x => console.log('  ', x.code, '|EN:', x.en, '|CN:', x.cn, '|AP:', x.ap));

// ---- 当前257行清单，按4位基础编码统计泰文覆盖 ----
const lim = JSON.parse(fs.readFileSync(REF + '/limits_new.json', 'utf8'));
const base4 = code => { const m = String(code).match(/^\d{4}/); return m ? m[0] : String(code); };
const thByBase = {};
th38.forEach(x => { const b = base4(x.code); if (hasThai(x.th) && !thByBase[b]) thByBase[b] = x; });
const covered = lim.filter(x => thByBase[base4(x.code)]);
const uncoveredBases = [...new Set(lim.map(x => base4(x.code)).filter(b => !thByBase[b]))].sort();
console.log('\n泰文基础编码可覆盖行数:', covered.length, '/', lim.length);
console.log('无泰文基础编码数:', uncoveredBases.length);
console.log('无泰文基础编码:', uncoveredBases.join(', '));
console.log('\n=== th38 完整清单 ===');
th38.forEach(x => console.log(x.code, '|', x.cn, '|', x.en, '|', x.th));
