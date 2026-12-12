# AiMemory · v2.2

在 Codex 和 Google Antigravity 里，**照平常的说法讲就行**。你可以直接指出值得记住的事，也可以在重要进展后让 AI 自动保存。不必记技能名和任务编号。

## 第一次用

[安装或更新](#安装或更新)后，在你实际开发的项目里说一句：

> 这个项目帮我记进度，重要的地方自动存，明天我想接着做。

AI 会先查看项目，再和你确认保存到哪里、谁来写、什么时候存。个人在同一台电脑、同一个 Git 工作树开发，建议选择**本地保存、重要进展自动存**，由你指定当前助手为唯一写入者。确认后才会改项目规则和忽略设置。已有旧版项目也可以直接这样说，保留原有规则和任务编号。

## 工作中怎么说

比如今天刚修好了一个模型初始化问题。

> **你**　以后跑模型前都先加载数据字典，这个别忘了。
>
> **AI**　我建议把这条写进模型的操作说明，注明适用范围和验证依据。确认后再更新。

> **你**　今天先到这。
>
> **AI**　已保存到本机。初始化问题已修复，完整仿真还没跑。明天说“接着来”就行。

第二天打开同一个项目，可以先问“昨天弄到哪了”，也可以直接说“接着把仿真跑完”。前一句只回顾，后一句会先核对现场，再按你的要求继续。

这些都是示例，用自己的话表达同样的意思即可。**实在想不起来，就说“记一下”**。刚强调了某件事，就只处理那一点。没有特指时，整理这次工作的进度、阻塞和下一步。涉及长期项目规则或改掉旧约定，会先说明改动并等你确认。

- 想换电脑或开新窗口，直接说“我要换电脑了”或“帮我收个尾”。AI 会说明哪些内容仍在本机。
- 不想保存就说“这段别记”。只读回顾、普通问答、举例和询问用法都不会触发保存。对话结束不会自动关掉任务。
- 看到 **未落盘** 时，下一次需要把摘要带到新会话。没有可靠线索时，AI 会问你要继续哪件事。说任务主题即可。

自动保存由参与当前会话的 AI 根据进展触发，不会在后台记录每句话。突然关闭窗口可能丢失最后一次保存以后的进度。重要节点可直接提醒 AI 保存，并查看它反馈的实际结果。

## 选好保存方式

| 项目设置 | 什么时候用 | 换会话时需要什么 |
|---|---|---|
| `reply-only` | 暂不写文件、非 Git 项目或只读审阅 | 把上一次摘要带到新会话 |
| `local` | 同一台机器、同一个 Git 工作树 | 保留原工作树及 `.agents/local/` |
| `local+shared` | 换电脑、工作树、负责人或云端环境 | 共享任务来源、可取回的代码提交及必要模型和数据 |

启用本地交接时，可选“重要进展自动存”（`on-progress`）或“我要求时才存”（`on-request`）。未选择自动保存时，只在明确要求保存时写入。AI 会把实际选择、任务来源、定位方式和写入者信息记录到项目 `AGENTS.md` 中。已有设置不会因更新插件而自动改变。

本地稿在 `.agents/local/handoff/`。前台任务保存后，`.agents/local/current.json` 只记录任务编号和版本。没有编号的新本地任务会自动获得一个编号。用户明确指定任务时以用户的选择为先。工作树里的指针不记录完成状态，也不随 Git 传输。整个 `.agents/local/` 应被 Git 忽略并保持未跟踪。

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

从 v2.0 或 v2.1 升级时，在业务项目里说：

> 保留这个项目原来的记忆和任务，更新到新版。以后重要进展自动记，先告诉我要改哪些地方。

新交接记录使用 JSON 格式的 YAML 1.2 文件头和 Markdown 正文。读取缩进式旧 YAML 时，助手需要 PyYAML。检查器以隔离模式调用助手，建议使用已安装 PyYAML 的虚拟环境。缺少依赖时会保留旧稿并拒绝覆盖。出现版本冲突时，先重新读取并核实两方增量。

AI 可以代为执行检查。以下是 Windows 下从业务项目根目录手动检查的示例。没有模块或任务时省略对应参数。

```powershell
$check = Join-Path $HOME '.agents/skills/project-memory/scripts/memory_check.py'
py -3 -B $check --root .
py -3 -B $check --root . --route src --require README.md
py -3 -B $check --root . --local-task T-42
py -3 -B $check --root . --shared-task T-42
```

`--shared-task` 仅检查已跟踪的纯 Git 记录。检查器不会查询 Issue，也不会运行交接稿中的命令。规则字节数为静态估算。保存、锁和版本检查的输入示例见 [本地记录格式与操作](skills/handoff/references/local-notes.md)。

## 维护资料

[架构与边界](docs/memory-architecture-v2.md) · [自动回归与客户端验收](docs/evaluation.md) · [经验沉淀方法](skills/project-memory/references/knowledge-promotion.md) · [版本变化](CHANGELOG.md)
