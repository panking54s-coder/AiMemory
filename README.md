# AiMemory · v2.1

给 Codex 和 Google Antigravity 使用的项目记忆与任务交接技能包。安装一次后，在**要开发的项目目录**里对 AI 说话即可。

- **project-memory** 管理项目规则、任务存放位置和可复用经验。用于初始化、接入、迁移和整理。
- **handoff** 保存一次交接，或按任务 ID 恢复工作。只读回顾不会改动任何记录。

## 先试一次

假设你在同一台电脑、同一个 Git 工作树里做开发。第一次使用时，在业务项目里说：

> 用 project-memory 接入这个已有项目。启用本地交接，当前由我指定你为唯一写入者。暂不使用共享任务平台。先给我看将要修改的文件。

确认方案后让 AI 应用。一个新项目可以把“接入这个已有项目”改为“初始化这个新项目”。未确认前只做访谈或只读勘察。

| 什么时候 | 直接对 AI 说 |
|---|---|
| 今天开始 | 这次任务编号 T-42，目标是修复空输入解析。 |
| 准备收工 | 用 handoff 保存 T-42，写清关键改动、阻塞、验证范围和下一步。 |
| 明天先回顾 | 继续任务 T-42，只读。分别告诉我记录、成果和验证是否可用。 |
| 继续动手 | 继续任务 T-42，核对现场后完成剩余修改并运行相关测试。 |
| 准备换电脑 | 交接 T-42 给另一台电脑。列出已共享和仅在本机的内容，未经许可不要推送。 |
| 里程碑结束 | 用 project-memory 整理这次踩坑经验，保留证据和复核条件，先给我提案。 |
| 整理旧规则 | 用 project-memory 审计旧记忆，给出冲突、保留项和迁移方案。 |

任务编号使用字母、数字、连字符或下划线，最长 64 个字符。保留同一任务的编号，别把它分配给新任务。交接成功时会看到保存位置和版本号。看到 **未落盘** 时，下一次需要把摘要一并提供给 AI。

## 选好保存方式

| 项目设置 | 什么时候用 | 换会话时需要什么 |
|---|---|---|
| `reply-only` | 暂不写文件、非 Git 项目或只读审阅 | 把上一次摘要带到新会话 |
| `local` | 同一台机器、同一个 Git 工作树 | 保留原工作树及 `.agents/local/handoff/T-42.md` |
| `local+shared` | 换电脑、工作树、负责人或云端环境 | 共享任务来源、可取回的代码提交及必要模型和数据 |

根 `AGENTS.md` 记录实际保存模式、唯一状态来源、任务 ID 映射及谁能指定写入者。未启用状态平台时可选 `none`。本地稿只补充现场信息。启用本地交接必须让 Git 忽略 `.agents/local/`，并确保该目录下的记录没有被跟踪。

**跨机器要单独交付任务信息和成果。** 安装技能、复制技能目录或只推送这个工具仓库，都不会同步业务项目的本地草稿。

例如，已有 GitHub Issues 的团队可以在业务项目里说：

> 用 project-memory 把交接方式设为 local+shared。状态以当前 GitHub 仓库 Issues 为准，T-数字 对应本仓库同编号 Issue。写入者由我指定。只修改我确认的项目设置。

若团队不使用 Issue / Draft PR，可选纯 Git 记录 `.agents/tasks/<任务ID>.md`。先通过团队流程发布代码，再用下一次文档变更引用已落地的完整提交号。接收方必须能实际取得文件。发布代码、更新 Issue 或推送记录需要相应授权。

## 安装或更新

安装器需要 **Python 3.10+**。本地交接还需要 Git。常规使用只依赖标准库。进入本仓库根目录后，按平台选择命令。

### Windows PowerShell

```powershell
# 首次安装
.\install.ps1

# 已安装时先预览，再更新
.\install.ps1 -Force -DryRun
.\install.ps1 -Force
```

### macOS / Linux

```bash
# 首次安装
./install.sh

# 已安装时先预览，再更新
./install.sh --force --dry-run
./install.sh --force
```

默认复制到 `~/.agents/skills/`。复制模式在 `git pull --ff-only` 后重跑更新命令。若长期保留本仓库，可以改用 `.\install.ps1 -Mode link -Force` 或 `./install.sh --mode link --force`。链接模式依赖仓库路径且直接使用检出的文件，更新前请确认来源可信。强制更新会替换这两个同名技能目录，定制内容请先另存。

安装器预检两份完整技能、真实路径和配置，暂存校验后再替换。启动后若发现残留的 `.memory-install`，先检查其中的备份，再决定恢复方式。Antigravity 的 `~/.gemini/config/skills.json` 使用绝对路径。新注册仅包含这两个技能。已有的自定义过滤项会保留并在隐藏技能时提示。

打开新会话检查是否能找到 `project-memory` 与 `handoff`。Codex 可输入 `$` 查看可选技能。Antigravity CLI 可运行 `/skills`。已有项目副本时核对实际来源，确保说明和脚本来自同一版本。参见 [Codex 技能](https://developers.openai.com/codex/skills/) 和 [Antigravity 发现清单](https://antigravity.google/docs/customization-discovery/)。

要把交接功能随业务项目分发，复制整个 `skills/handoff/` 到业务仓库 `.agents/skills/handoff/`，连同 `scripts/` 一起走项目评审流程。只有全局安装的技能不会自动出现在其他机器上。

## 旧版升级和检查

安装 v2.1 不会自动重写业务项目。之前已使用 v2.0 时，在该项目中说：

> 用 project-memory 迁移到 v2.1。保留原规则与任务 ID，补齐保存模式、状态来源、定位规则和写入者。检查项目内的旧版 handoff，先列改动清单。

新交接记录使用 JSON 格式的 YAML 1.2 文件头和 Markdown 正文。读取缩进式旧 YAML 时，助手需要 PyYAML。检查器以隔离模式调用助手，建议使用已安装 PyYAML 的虚拟环境。缺少依赖时会保留旧稿并拒绝覆盖。出现版本冲突时，先重新读取并核实两方增量。

AI 可以代为执行检查。以下是 Windows 下从业务项目根目录手动检查的示例。没有模块或任务时省略对应参数。

```powershell
$check = Join-Path $HOME '.agents/skills/project-memory/scripts/memory_check.py'
py -3 -B $check --root .
py -3 -B $check --root . --route src --require README.md
py -3 -B $check --root . --local-task T-42
py -3 -B $check --root . --shared-task T-42
```

`--shared-task` 仅检查已跟踪的纯 Git 记录。检查器不会查询 Issue，也不会运行交接稿中的命令。规则字节数为静态估算。保存、锁和版本检查的输入示例见 [handoff 协议](skills/handoff/SKILL.md)。

## 维护资料

[架构与边界](docs/memory-architecture-v2.md) · [自动回归与客户端验收](docs/evaluation.md) · [经验沉淀方法](skills/project-memory/references/knowledge-promotion.md) · [版本变化](CHANGELOG.md)
