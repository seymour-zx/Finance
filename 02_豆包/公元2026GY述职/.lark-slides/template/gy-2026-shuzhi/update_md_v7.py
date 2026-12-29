import io
p = r'D:\Universal Space\Finance\公元2026GY述职\述职素材与决策记录.md'
s = io.open(p, encoding='utf-8').read()
s = s.replace('当前对应 PPT 版本：v6', '当前对应 PPT 版本：v7')
s = s.replace('| 7 | 履职三主线 |', '| 7 | 履职三主线 |')
s = s.replace('9月完成会计科目与三表勾稽设计', '10月完成会计科目与三表勾稽设计')
s = s.replace('07月赴泰衔接与审计收尾 / 09月科目与三表设计定稿 / 10月历史账套结构化 / 12月三年度账套上线', '07月赴泰衔接与审计收尾 / 10月科目与三表设计定稿 / 11月历史账套结构化 / 12月三年度账套上线')
anchor = '| v6　12-23 17:03 |'
i = s.index(anchor); j = s.index('\n', i)
line = s[i:j]
s = s.replace(line, line + '\n| v7　12-23 17:16 | 同步时间口径：第 7 页“9月完成会计科目与三表勾稽设计”改 10 月；第 8 页里程碑 09月→10月、10月→11月 | 用户确认按实际完成时间对齐。 |')
io.open(p, 'w', encoding='utf-8').write(s)
print('ok')