# Cross-Tool Agent Memory Skills (`project-memory` + `handoff`)

面向 **OpenAI Codex** 与 **Google Antigravity** 的跨工具分层记忆与任务交接技能包（v2.0 联合评审版）。

## 包含内容

```text
.
├── skills/
│   ├── project-memory/          # 记忆系统维护 Skill（初始化 / 接入 / 迁移 / 定期整理）
│   │   ├── SKILL.md
│   │   ├── assets/agents-template.md
│   │   └── references/
│   └── handoff/                 # 独立极简日常交接 & 显式续作 Skill（Schema v1）
│       └── SKILL.md
├── docs/
│   └── memory-architecture-v2.md # 完整 v2.0 架构规范、V1-V4 门槛与 10 场景评估打分卡
├── install.ps1                  # Windows 一键安装脚本
└── install.sh                   # macOS / Linux 一键安装脚本
```

## 换电脑一键安装

克隆本仓库后，执行对应平台的一键脚本即可同时打通 **Codex**（原生发现 `~/.agents/skills`）与 **Antigravity**（自动写入/合并 `~/.gemini/config/skills.json`）：

### Windows (PowerShell)

```powershell
# 默认安全复制模式（推荐：即使以后移动或删除本仓库目录也不会失效）
.\install.ps1

# 覆盖已有同名 Skill
.\install.ps1 -Force

# 联接模式（适合把仓库固定放在长期目录，git pull 后双端实时生效，无需管理员权限）
.\install.ps1 -Mode link -Force
```

### macOS / Linux

```bash
chmod +x ./install.sh

# 默认安全复制模式
./install.sh

# 覆盖已有同名 Skill
./install.sh --force

# 符号链接模式（git pull 后双端实时生效）
./install.sh --mode link --force
```

> 安装完成后，在 **Codex** 或 **Antigravity** 中**开启新对话**即自动生效。

## 日常使用速查

| 场景 | 直接对 AI 说 | 触发的 Skill |
|---|---|---|
| 新建空项目初始化 | `用 project-memory 初始化这个新项目` | `project-memory` |
| 已有旧仓库首次接入 | `用 project-memory 接入记忆系统` | `project-memory` |
| 历史庞杂规则迁移瘦身 | `用 project-memory 重构现有记忆` | `project-memory` |
| 里程碑后定期整理体检 | `用 project-memory 整理一下记忆` | `project-memory` |
| 停工 / 切换工具交接 | `handoff`（或“交接一下”） | `handoff` |
| 换工具或隔天恢复任务 | `继续任务 T-1` | `handoff` |

## 推送到个人私有仓库同步

```bash
git remote add origin <你的私有仓库 URL>
git push -u origin main
```

以后在任意电脑更新本仓后执行 `git pull`，若使用 `copy` 模式再跑一次 `.\install.ps1 -Force`（或 `./install.sh --force`），若使用 `link` 模式则无需任何操作。

## 单项目共享（给同事或云端 Codex 用）

`project-memory` 只需留在本机全局；如果某个具体项目需要换机器或云端 Codex 无需全局配置也能做交接，只需将 `skills/handoff/` 复制到该业务仓库的 `.agents/skills/handoff/` 并提交进 Git。
