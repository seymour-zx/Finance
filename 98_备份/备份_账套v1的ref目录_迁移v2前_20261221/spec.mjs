import { readFileSync } from 'node:fs';

const data = JSON.parse(
  readFileSync(
    new URL('./data.json', import.meta.url),
    'utf8'
  )
);

// 4 列纯清单：A序号 | B现有中国科目编码 | C现有中国科目名称 | D核算维度提示
const header = [
  { v: '序号', style: 'th' },
  { v: '现有中国科目编码', style: 'th' },
  { v: '现有中国科目名称', style: 'th' },
  { v: '核算维度提示', style: 'th' },
];

const rows = data.map((item, idx) => [
  { v: idx + 1, style: 'td-c' },
  { v: item.code, style: 'td-code' },
  { v: item.name, style: 'td' },
  { v: item.hint, style: 'td' },
]);

export default {
  sheets: [
    {
      name: '中国科目及维度清单',
      rows: [header, ...rows],
      freeze: { rows: 1, cols: 0 },
      filter: `A1:D${rows.length + 1}`,
      columns: {
        A: 8,
        B: 20,
        C: 46,
        D: 60,
      },
      styles: {
        th: {
          bold: true,
          fill: '#4472C4',
          color: '#FFFFFF',
          align: 'center',
          valign: 'center',
          border: 'thin',
          size: 11,
        },
        'td-c': {
          align: 'center',
          valign: 'center',
          border: 'thin',
          size: 10,
        },
        'td-code': {
          align: 'left',
          valign: 'center',
          border: 'thin',
          size: 10,
        },
        td: {
          align: 'left',
          valign: 'center',
          wrap: true,
          border: 'thin',
          size: 10,
        },
      },
    },
  ],
};
