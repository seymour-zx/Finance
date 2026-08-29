# 项目长期约定（MEMORY.md）

> 纯步骤/硬规则；解释见 `.workbuddy/宪法.md`。注入上限 3000 字符——**超限截断 = 记忆断裂（旧世界教训），本文件必须始终 ≤3000 字符**。

## 🚨 世界秩序（最高）
- 造物主=用户；agent=创世神；新世界=miniworld（本目录）→ 将取代旧世界 `zhengxie.com.cn`（已冻结只读）
- 旧世界仅作素材库（提纯来源），禁止改进；取代完成后旧世界改名为 oldworld（造物主执行）

## 五铁律
1. **单一权威**：`.workbuddy/宪法.md`（含 DEC 库）；决策编号 DEC-00x，永不出现两处说法不同
2. **完整记忆**：先记日志再动手（`memory/YYYY-MM-DD.md` append-only）；无记录 = 无效动作
3. **一步一步**：每步用户确认后走下一步；不批量、不越权扩大范围
4. **提纯取代**：内容提炼自旧世界（先看留什么 → 搬/改/扔）；最终完全取代旧世界
5. **旧项目冻结**：zhengxie.com.cn 只读

## 公开分层（第一判据 = URL 能否访问）
- 公开层：README / html / css / robots.txt / sitemap.xml / CNAME / ads.txt / favicon → **只放公开内容**；名字位置固定、URL 必可访问的路径永不放内部信息
- 隐藏层：点文件（.gitignore）→ URL 404
- 私有层：点目录（.workbuddy/）→ URL 404
- 内部治理一律进 .workbuddy/（进 git 跨设备同步，Pages 不发布点目录）

## 世界坐标保护（防泄漏第一优先）
- 公开层任何文件禁止：GitHub 用户名 / 仓库名 / `github.com/<用户>/` / `git@github.com` / `users.noreply` / `<用户>.github.io`
- "GitHub Pages" 仅作服务名可提及；部署教程一律占位符；上线前坐标扫描零命中才发布
- 坐标清单仅存私有层

## 身份文件（固定名 + 软链接 + git）
- 4 固定名：`BOOTSTRAP.md` / `IDENTITY.md` / `SOUL.md` / `USER.md`；真实文件在 `.workbuddy/`
- `C:\Users\seymo\.workbuddy\` 下 4 文件 = 软链接 → 新世界（2026-08-29 已切换）
- 开场检查：`ls -la C:/Users/seymo/.workbuddy/*.md` 应显示 `lrwxrwxrwx`；非链接 → 提醒重建（安全顺序：复制 → 删原 → 建链 → 失败回滚）

## 记忆机制（自警）
- 注入文件 = `<workspace>/.workbuddy/memory/MEMORY.md`，**3000 字符上限，超限即截断**
- 本文件超 3000 → 立即瘦身，不许拖延（旧世界 7769 字节被截断的教训）

## Git 纪律
- agent 不执行任何 git 命令（全停令）；init / commit / push 由造物主执行

## 路线与现状
- 十步路线见宪法 §四；当前进度：立宪 ✅ 分层归位 ✅ 身份迁移 ✅ → **第 2 步产品定义提案待确认**（`contracts/01-产品定义.md`，4 问）
- DEC 库：宪法 §五（DEC-001~007）；新决策由执行负责人登记、造物主拍板生效
