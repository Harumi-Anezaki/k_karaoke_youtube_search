# YouTube 播放量搜索工具

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

一款 Python 命令行工具，按关键词搜索 YouTube，并以表格形式仅列出播放量达到所选标准的视频。

## 主要功能

- 按播放量从高到低搜索与关键词匹配的视频，最多 200 个
- 按两档标准（800 万次以上／8000 万次以上）筛选视频
- 以 Markdown 表格显示标题、URL、播放量、发布日期、频道和时长
- 在退出之前可以连续进行多次搜索

## 运行环境与前提条件

- **Python**：Python 3（已在 3.12 上确认可运行）
- **依赖包**：`google-api-python-client`、`pandas`、`python-dotenv`、`tabulate`
- **API 密钥**：YouTube Data API v3 密钥（可在 [Google Cloud Console](https://console.cloud.google.com/) 获取）

## 安装与启动

### 1. 安装依赖包

```bash
pip install -r requirements.txt
```

### 2. 设置 API 密钥

将 `.env.example` 复制为名为 `.env` 的文件，并把 `YOUR_API_KEY` 替换为您自己的密钥。

```text
YOUTUBE_API_KEY=YOUR_API_KEY
```

### 3. 启动

```bash
python main.py
```

如果缺少必需的依赖包，本工具会显示缺少的包名和安装命令。请执行该命令，然后重新启动本工具。

### 4. 搜索步骤

1. 输入搜索关键词（输入 `q` 退出）。
2. 用 `A` 或 `B` 选择播放量标准。
3. 显示结果表格后，返回关键词输入界面。

## 配置项与环境变量

| 项目 | 说明 |
|---|---|
| `YOUTUBE_API_KEY` | YouTube Data API 密钥（位于 `.env` 或环境变量中；两者都有时以环境变量为准） |
| `MAX_SEARCH_LIMIT` | 搜索的最大视频数（位于 `main.py` 中，默认值 `200`） |

播放量标准如下。

| 选项 | 界面显示 | 实际标准 |
|---|---|---|
| `A` | 1000万（1000 万） | 8,000,000 次以上 |
| `B` | 1億（1 亿） | 80,000,000 次以上 |

## 注意事项与限制

- 请勿公开或分享已填入密钥的 `.env`（已通过 `.gitignore` 从 Git 中排除）。
- 更改密钥后，请重新启动本工具。
- 每次搜索最多调用约 8 次 API。超出每日配额时会报错。
- 时长达到 24 小时的视频，其时长会显示为“不明”（未知）。
- 搜索结果不会保存到文件。
- 界面文字仅提供日语。
