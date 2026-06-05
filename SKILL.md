---
name: job-hunter-cli
description: |
  BOSS 直聘终端操作助手。当用户有以下任何行为时触发：
  - 提到 BOSS 直聘、投简历、找工作、求职、面试、看岗位
  - 要求搜索职位、查看推荐、查看收藏、查看已投递、查看面试邀请、查看聊天记录
  - 要求批量打招呼、投递简历
  - 要求查看个人求职资料或求职状态
  - 提到"看看有没有新消息""今天有什么推荐""我投了哪些"

  本 skill 调用本地 boss-cli 工具完成所有操作，覆盖其全部子命令：search、batch-greet、greet、applied、favorites、interviews、chat、recommend、me、status、detail、show、export、cities、history。

  用户用自然语言表达即可，无需记忆具体 CLI 参数。skill 负责意图解析、参数映射、输出格式化。
metadata:
  short-description: BOSS 直聘终端全功能操作助手
---

# Job Hunter CLI — BOSS 直聘终端操作助手

## 依赖

- `boss-cli`（包名 `kabi-boss-cli`）
- 安装方式：`uv tool install kabi-boss-cli` 或 `pipx install kabi-boss-cli`
- `browser_cookie3` Python 包（用于从 Chrome 提取 cookie）
- 格式化脚本：`scripts/format_output.py`（随本 skill 一起安装）

### 检查 boss-cli 是否已安装

```bash
which boss || echo "请先安装 boss-cli: uv tool install kabi-boss-cli"
```

## 认证流程

BOSS 直聘的 `__zp_stoken__` 必须通过真浏览器获取。所有写操作（打招呼、投递）需要有效 stoken；读操作（查看类）需要有效 cookie。

### 检查当前登录状态

```bash
boss status
```

如果显示 `✅ 已登录` 且 `search=ok · recommend=ok`，则无需重新登录。

### 重新登录（cookie 过期时）

1. 用 Chrome 打开 https://www.zhipin.com
2. 点击右上角**登录** → Boss 直聘 APP **扫码**或**手机号验证码**
3. 登录成功后**保持 Chrome 打开**
4. 执行以下命令提取 cookie：

```bash
python3 -c "
import browser_cookie3, json
from pathlib import Path
cj = browser_cookie3.chrome(domain_name='zhipin.com')
cookies = {c.name: c.value for c in cj}
Path.home().joinpath('.config/boss-cli').mkdir(parents=True, exist_ok=True)
with open(Path.home()/'.config/boss-cli/credential.json', 'w') as f:
    json.dump({'cookies': cookies, 'saved_at': __import__('time').time()}, f, indent=2, ensure_ascii=False)
print('OK', len(cookies), 'cookies')
"
```

5. 验证：`boss status`

**注意**：boss-cli 自身也支持 `boss login` 命令自动提取浏览器 cookie，可作为上述手动流程的替代方案。

## 命令全集（自然语言 → boss-cli 映射）

解析用户意图时，按以下映射表选择子命令和参数：

| 用户意图 | boss 子命令 | 必需参数 | 可选筛选 |
|---------|------------|---------|---------|
| 搜索职位 | `boss search "关键词"` | 关键词 | `--city`, `--salary`, `--exp`, `--degree`, `--industry`, `--scale`, `--stage`, `--job-type`, `-p` |
| 批量打招呼/投递 | `boss batch-greet "关键词"` | 关键词 | `--city`, `-n`, `--salary`, `--exp`, `--degree`, `--dry-run`, `-y` |
| 向指定 Boss 打招呼 | `boss greet <securityId>` | securityId | — |
| 查看推荐职位 | `boss recommend` | — | `-p` |
| 查看收藏 | `boss favorites` | — | `-p` |
| 查看已投递 | `boss applied` | — | `-p` |
| 查看面试邀请 | `boss interviews` | — | — |
| 查看聊天记录 | `boss chat` | — | — |
| 查看浏览历史 | `boss history` | — | `-p` |
| 查看职位详情 | `boss detail <securityId>` 或 `boss show <编号>` | securityId/编号 | — |
| 查看个人资料 | `boss me` | — | — |
| 查看登录状态 | `boss status` | — | — |
| 导出搜索结果 | `boss export "关键词"` | 关键词 | `--city`, `--format` (csv/json) |
| 列出城市代码 | `boss cities` | — | — |

### 关键词策略

使用精准关键词提高匹配度，例如：
- 目标公司 + 岗位：`"青云 售前"`
- 技术方向：`"AI 应用工程师"`
- 混合搜索：`"软通动力 AI"`

## 参数自动转换

从自然语言提取以下筛选条件，自动映射到 CLI 参数：

| 自然语言 | CLI 参数 | 示例值 |
|---------|---------|--------|
| 城市/地点 | `--city` | `北京`, `上海`, `杭州` |
| 数量/投几个 | `-n`, `--count` | `2`, `5`, `10` |
| 薪资 | `--salary` | `20-30K`, `15-20K` |
| 经验 | `--exp` | `1-3年`, `3-5年`, `5-10年` |
| 学历 | `--degree` | `本科`, `硕士` |
| 行业 | `--industry` | `人工智能`, `互联网`, `金融` |
| 公司规模 | `--scale` | `100-499人`, `1000-9999人` |
| 融资阶段 | `--stage` | `A轮`, `B轮`, `已上市` |
| 职位类型 | `--job-type` | `全职`, `实习` |
| 第几页 | `-p`, `--page` | `1`, `2` |
| 预览/不发送 | `--dry-run` | 布尔 |
| 跳过确认 | `-y`, `--yes` | 布尔 |

**默认值**：
- 城市：`北京`
- 单次投递数量：`2`
- 一天总量上限：`20`

## 输出格式化

所有 `boss` 命令的输出通过格式化脚本转为可读 Markdown：

```bash
boss <command> [args] | python3 scripts/format_output.py
```

**格式化规则**：
- `batch-greet`：本身已输出 Markdown 表格，直接透传
- `search`, `recommend`, `favorites`, `applied`：原始 YAML/JSON → Markdown 表格（编号、时间、职位、公司、薪资、地点、经验、学历）
- `interviews`：Markdown 表格（公司、职位、时间、地点、状态）
- `chat`：Markdown 表格（Boss、职位、公司、最新动态）
- `me`：结构化个人信息
- `status`：直接透传
- 无法解析时：pretty-print JSON

**展示给用户时**：
1. 先展示格式化后的表格/信息
2. 如果结果为空，明确说明"未找到数据"
3. 对于 `batch-greet`，明确标注哪些是预览（dry-run）哪些是实际发送

## 执行规则

### 投递节奏
- `batch-greet` 之间间隔 **30-60 秒**（防"操作过于频繁"）
- 一天总量 **≤ 20 个**
- 单次默认 **2 个**，用户未指定数量时不要自动加大

### 禁止操作
- `boss logout`（会清除已保存的 cookie）
- `boss status` 单独作为用户请求时（仅用于内部诊断）
- `boss search` 单独搜索后不跟进任何操作（浪费配额；搜索应服务于投递或查看）

### 多步骤任务处理
当用户说"帮我投 X 公司和 Y 公司"时：
1. 先对第一家公司执行 `batch-greet`
2. 等待 30-60 秒
3. 再对第二家公司执行
4. 汇总结果：`成功 X / 总计 Y`

## 故障排查

| 现象 | 原因 | 解决 |
|------|------|------|
| `__zp_stoken__ 已过期` | cookie 失效 | 重新走认证流程（Chrome 登录 + 提取 cookie） |
| `操作过于频繁` | 触发频率限制 | 等待 30-60 秒再试 |
| `浏览器未能生成 __zp_stoken__` | 非 Chrome 登录 | 改用 Chrome 手动登录，不用 CLI QR |
| 命令返回空/无数据 | cookie 过期或权限不足 | 先运行 `boss status` 检查，必要时重新登录 |
| `boss-cli` 未找到 | 未安装或未在 PATH | 运行 `uv tool install kabi-boss-cli` 安装 |

## 边界与约束

1. **诚实原则**：如实汇报每个岗位的投递状态，不虚报成功数。
2. **频率保护**：即使用户要求"快点投完"，也必须遵守 30-60 秒间隔和 20/天上限。这是反封号的硬规则。
3. **数据安全**：不打印完整 cookie 内容。`boss status` 的输出可以展示，但不要把 `credential.json` 的内容贴给用户。
4. **匹配度提醒**：如果用户背景和岗位要求明显不匹配（如纯开发岗要求 LeetCode / 核心算法），诚实提醒并建议换方向。

## 无明确意图时的处理

如果用户只说"帮我看看 BOSS 直聘"但没有具体意图：
1. 先运行 `boss status` 检查登录状态
2. 运行 `boss recommend` 查看今日推荐
3. 询问用户："你想搜索特定岗位、查看收藏/已投/面试，还是批量投递？"
