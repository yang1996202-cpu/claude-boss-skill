# Job Hunter CLI — Claude Code Skill for BOSS 直聘

在 Claude Code 里用自然语言操作 BOSS 直聘的 skill。

本 skill 是 [boss-cli](https://github.com/jackwener/boss-cli)（`kabi-boss-cli`）的配套层，提供：
- **自然语言意图映射** — 你说"帮我投 3 个 AI 售前"，skill 自动转成 `boss batch-greet`
- **统一输出格式化** — 原始 YAML/JSON → Markdown 表格
- **参数自动推导** — 城市、薪资、经验等筛选条件从自然语言自动提取

---

## 依赖

1. **boss-cli**（≥ 0.3.5）
   ```bash
   uv tool install kabi-boss-cli
   # 或
   pipx install kabi-boss-cli
   ```

2. **Claude Code**

---

## 安装

```bash
cd ~/.claude/skills/
git clone https://github.com/<your-name>/claude-boss-skill.git job-hunter-cli
```

或手动复制：
```bash
mkdir -p ~/.claude/skills/job-hunter-cli/scripts
cp SKILL.md ~/.claude/skills/job-hunter-cli/
cp scripts/format_output.py ~/.claude/skills/job-hunter-cli/scripts/
```

---

## 使用

安装后直接说自然语言即可触发 skill：

| 你说 | 实际执行 |
|------|---------|
| "搜索北京的 AI 售前，薪资 20K 以上" | `boss search "AI售前" --city 北京 --salary 20-30K` |
| "帮我投 3 个青云售前" | `boss batch-greet "青云 售前" --city 北京 -n 3 -y` |
| "看看我收藏了哪些岗位" | `boss favorites` |
| "今天打招呼了几个人？" | `boss applied` + `boss chat` |
| "看看有没有面试邀请" | `boss interviews` |
| "预览一下，不发送" | `boss batch-greet ... --dry-run` |

---

## 认证

BOSS 直聘需要浏览器 cookie 才能操作。

**方式一：boss-cli 自动提取（推荐）**
```bash
boss login
```

**方式二：Chrome 手动提取**
1. Chrome 打开 https://www.zhipin.com 并登录
2. 运行 skill 里的 cookie 提取脚本
3. 验证：`boss status`

---

## 限制

- 一天总量 ≤ 20 个投递
- `batch-greet` 之间间隔 30-60 秒
- 不支持发送聊天消息（BOSS 直聘 API 限制）
- 不支持编辑简历

---

## 和 boss-cli 通用 skill 的区别

| | [boss-cli/SKILL.md](https://github.com/jackwener/boss-cli/blob/main/SKILL.md) | 本 skill |
|---|---|---|
| **定位** | 通用 Agent skill | Claude Code 专用 |
| **受众** | 所有 AI Agent（Claude、GPT、Cursor） | 仅 Claude Code |
| **输出** | `--json` + `jq` 管道 | Markdown 表格（`format_output.py`） |
| **交互** | 命令式 | 自然语言意图映射 |
| **安装** | 随 boss-cli 仓库一起 | 单独 clone 到 `~/.claude/skills/` |

---

## License

MIT
