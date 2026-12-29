import fs from 'fs';

const REF = 'C:/Universal Space/Finance/04_科目与规则/.GY_泰国子公司财务全套_2025_v1_含COA·账务·报表·审计·结账_20261218.ref';
const th38 = JSON.parse(fs.readFileSync(REF + '/th38.json', 'utf8'));
const coaMap = JSON.parse(fs.readFileSync(REF + '/coa_map.json', 'utf8'));
const lim = JSON.parse(fs.readFileSync(REF + '/limits_new.json', 'utf8'));

// 中国4位基础编码 -> th38索引（按科目语义映射；两套编码体系不同，禁止按编码直连）
// 无对应标准科目的中国基础编码不列入 -> 三语留空
const SEM = {
  '1001': 0,  '1002': 0,  '1122': 1,  '1123': 2,  '1221': 3,  '1403': 4,
  '1405': 4,  '1406': 4,  '1490': 6,  '1601': 7,  '1602': 8,  '1811': 11,
  '2202': 12, '2211': 13, '2221': 14, '2241': 16, '2253': 18, '2701': 20,
  '4001': 22, '4103': 26, '4104': 25, '6001': 27, '6051': 28, '6301': 35,
  '6401': 29, '6404': 30, '6601': 31, '6602': 32, '6603': 33, '6701': 34,
  '6711': 36, '6801': 37
};

const base4 = code => { const m = String(code).match(/^\d{4}/); return m ? m[0] : String(code); };
const apByCode = {};
coaMap.forEach(x => { apByCode[x.code] = x.ap; });

const out = lim.map(x => {
  const b = base4(x.code);
  const idx = SEM[b];
  const s = idx !== undefined ? th38[idx] : null;
  return {
    code: x.code,
    th: s ? s.th : '',
    en: s ? s.en : '',
    cn: s ? s.cn : '',
    ap: apByCode[x.code] !== undefined ? apByCode[x.code] : ''
  };
});
fs.writeFileSync(REF + '/add4.json', JSON.stringify(out, null, 0));

const filled = out.filter(x => x.th);
const empty = out.filter(x => !x.th);
console.log('总行数:', out.length, '| 三语已填:', filled.length, '| 留空:', empty.length);
console.log('适用性非空:', out.filter(x => x.ap).length);
const apStat = {};
out.forEach(x => { const k = x.ap || '(空)'; apStat[k] = (apStat[k] || 0) + 1; });
console.log('\n适用性取值分布:');
Object.keys(apStat).sort().forEach(k => console.log('  ', k, ':', apStat[k]));
const emptyBases = [...new Set(empty.map(x => base4(x.code)))].sort();
console.log('\n三语留空的基础编码(' + emptyBases.length + '个):', emptyBases.join(', '));
console.log('\n=== 映射样本(每个基础编码首行) ===');
const seen = new Set();
out.forEach(x => { const b = base4(x.code); if (!seen.has(b)) { seen.add(b); console.log(x.code, '|', x.th || '(空)', '|', x.en || '(空)', '|', x.cn || '(空)'); } });
