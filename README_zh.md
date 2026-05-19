# skill-tracker

Claude Code skill 使用量监控工具。追踪你的 AI 使用了哪些 skill、使用频率如何、跨项目分布怎样。

<p align="center">
  <a href="README.md">English</a> &bull;
  <a href="README_zh.md">中文</a>
</p>

## 工作原理

```
你在 Claude Code 中触发了一个 Skill
  → PostToolUse hook 自动触发
    → skill-tracker collect 捕获调用信息
      → 写入本地 SQLite 数据库
        → 随时查看统计数据
```

不需要手动记录，安装后全自动采集。

## 安装

```bash
# 方式一：克隆并链接
git clone https://github.com/suke-wu/skill-tracker.git
cd skill-tracker
ln -s "$(pwd)/skill-tracker" ~/.local/bin/skill-tracker

# 方式二：curl 一键安装（发布后可用）
# curl -fsSL https://raw.githubusercontent.com/suke-wu/skill-tracker/main/install.sh | sh

# 注册 hook 到 Claude Code
skill-tracker init -g

# 重启 Claude Code 生效
```

## 使用

```bash
# 查看总览统计
skill-tracker stats

# 查看使用频次 TOP 10
skill-tracker top

# TOP 5
skill-tracker top 5

# 最近调用记录
skill-tracker recent

# 按天统计趋势
skill-tracker daily

# 按周统计趋势
skill-tracker weekly

# 按项目查看分布
skill-tracker by-project

# 按来源类型查看（plugin/global/project）
skill-tracker by-type

# 生成 HTML 可视化报告（自动在浏览器打开）
skill-tracker html

# JSON 格式输出（所有命令通用）
skill-tracker stats --format json

# 按项目过滤
skill-tracker stats --project /path/to/project

# 按时间范围过滤
skill-tracker stats --from 2026-05-01 --to 2026-05-15
```

## 输出示例

```
$ skill-tracker stats

Skill Tracker - Usage Overview
==================================================
Total calls:       42
Unique skills:     8
Unique projects:   3
First call:        2026-05-15
Last call:         2026-05-19

By Type:
  plugin          21 (50%) █████████░░░░░░░░░░░
  global          14 (33%) ██████░░░░░░░░░░░░░░░
  project          7 (17%) ███░░░░░░░░░░░░░░░░░░

$ skill-tracker top 5

Top 5 Skills
----------------------------------------------------------------------
  #  Skill                               Type      Count     % Bar
----------------------------------------------------------------------
  1  superpowers:brainstorming           plugin        15  35.7 ██████████
  2  aihot                               global         8  19.0 █████░░░░░
  3  docx                                global         6  14.3 ████░░░░░░
  4  my-custom-skill                     project        5  11.9 ███░░░░░░░
  5  superpowers:writing-plans           plugin         4   9.5 ███░░░░░░░
```

## 架构

```
skill-tracker/
├── skill-tracker              # CLI 主入口
├── src/
│   ├── db.py                  # SQLite 数据库操作
│   ├── collector.py           # Hook 数据采集（<50ms）
│   ├── stats.py               # 统计查询
│   ├── render.py              # 终端 ASCII 渲染
│   ├── html_report.py         # HTML 报告生成
│   └── init_install.py        # 初始化/卸载命令
├── install.sh                 # 一键安装脚本
└── openspec/                  # 设计文档
```

**数据存储：** 遵循 OS 标准路径（macOS: `~/Library/Application Support/skill-tracker/usage.db`，Linux: `~/.local/share/skill-tracker/usage.db`）

**自动清理：** 超过 90 天的记录自动删除。

## 卸载

```bash
skill-tracker uninstall -g          # 仅移除 hook
skill-tracker uninstall -g --purge  # 同时删除数据库
```

## 系统要求

- Python 3.6+（无外部依赖）
- Claude Code

## 许可证

MIT
