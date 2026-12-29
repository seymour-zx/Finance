import fs from 'fs';
import path from 'path';
import { execSync } from 'child_process';

const ROOT = 'D:/Universal Space/Finance';
const KEYWORDS = ['坏账准备','存货跌价','在建工程','生产成本','制造费用','其他收益','信用减值','跌价准备','减值准备','建设','半成品','在产品','生产'];

function walk(dir, out = []) {
  for (const e of fs.readdirSync(dir, { withFileTypes: true })) {
    if (e.name.startsWith('.') || e.name === 'node_modules') continue;
    const p = path.join(dir, e.name);
    if (e.isDirectory()) walk(p, out);
    else if (/\.xlsx$/i.test(e.name)) out.push(p);
  }
  return out;
}

const files = walk(ROOT);
console.log('扫描 xlsx 文件数:', files.length);

const thaiRe = /[\u0E00-\u0E7F]/;

for (const f of files) {
  let names;
  try { names = execSync(`unzip -Z1 "${f}"`, { stdio: ['ignore','pipe','ignore'] }).toString().split(/\r?\n/); }
  catch { continue; }
  const sheets = names.filter(n => /^xl\/worksheets\/sheet\d+\.xml$/.test(n));
  let hasSS = names.includes('xl/sharedStrings.xml');
  let ssXml = '';
  if (hasSS) {
    try { ssXml = execSync(`unzip -p "${f}" xl/sharedStrings.xml`, { stdio: ['ignore','pipe','ignore'] }).toString(); } catch {}
  }
  // 提取所有 <si> 文本
  const siTexts = [...ssXml.matchAll(/<si>([\s\S]*?)<\/si>/g)].map(m => {
    let s = ''; for (const t of m[1].matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)) s += t[1];
    return s.replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>');
  });
  const thaiInSS = siTexts.filter(t => thaiRe.test(t));
  // 每个 sheet 的内联字符串
  let thaiInline = [];
  for (const sh of sheets) {
    let sx = '';
    try { sx = execSync(`unzip -p "${f}" ${sh}`, { stdio: ['ignore','pipe','ignore'] }).toString(); } catch { continue; }
    for (const m of sx.matchAll(/<t[^>]*>([\s\S]*?)<\/t>/g)) {
      const t = m[1].replace(/&amp;/g,'&').replace(/&lt;/g,'<').replace(/&gt;/g,'>');
      if (thaiRe.test(t)) thaiInline.push(sh.replace(/.*\//,'') + ': ' + t);
    }
  }
  const allThai = [...thaiInSS, ...thaiInline];
  if (allThai.length) {
    console.log('\n###', path.relative(ROOT, f));
    console.log('  含泰文单元格文本数:', allThai.length);
    // 找与关键词同现的行:若某泰文对应的同一 si 或邻近有中文关键词
    const hits = siTexts.filter(t => KEYWORDS.some(k => t.includes(k)));
    if (hits.length) { console.log('  含目标关键词的中文文本(共享字符串):'); hits.slice(0,30).forEach(h=>console.log('   -',h)); }
    // 打印泰文样本(去重)
    const uniq = [...new Set(allThai)];
    console.log('  泰文样本(前25条):');
    uniq.slice(0,25).forEach(t=>console.log('   *',t));
  } else {
    const hits = siTexts.filter(t => KEYWORDS.some(k => t.includes(k)));
    if (hits.length) console.log('\n###', path.relative(ROOT, f), '(无泰文) 含关键词中文:', hits.slice(0,10).join(' / '));
  }
}
