# AI 助手 CLI

一个终端中的 AI 编程助手，基于 LangChain 和 LangGraph 构建，支持工具调用和工作流引擎。

## 功能特性

- **交互式聊天模式**: 命令行聊天，支持流式响应
- **完整 TUI 模式**: 基于 Textual 的丰富终端用户界面
- **多模型支持**: 支持 OpenAI、Anthropic 及其他 OpenAI 兼容 API
- **会话管理**: 对话历史和上下文管理
- **斜杠命令**: 内置帮助、清除历史等命令
- **非交互模式**: 可从脚本中单次提问
- **工具调用系统**: AI 可自动使用工具执行文件操作、代码执行等任务
- **LangGraph 工作流**: 基于状态图的智能工作流引擎
- **Agent 架构**: 支持多轮对话、条件分支和工具选择

## 安装

### 使用虚拟环境（推荐）

```bash
# 创建虚拟环境
python -m venv venv

# 激活虚拟环境
# Windows:
.\venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# 从源码安装
pip install -e .

# 或安装开发依赖
pip install -e ".[dev]"
```

## 快速开始

### 1. 初始化配置

```bash
workh init
```

初始化向导会引导你配置以下三个环境变量：

| 环境变量 | 说明 | 示例 |
|---------|------|------|
| `MODEL_BASE_URL` | API 基础地址 | `https://api.openai.com/v1` |
| `MODEL_NAME` | 模型名称 | `gpt-4` |
| `MODEL_API_KEY` | API 密钥 | `sk-xxx` |

### 2. 配置环境变量

#### Windows (PowerShell)

```powershell
$env:MODEL_BASE_URL = "https://api.openai.com/v1"
$env:MODEL_NAME = "gpt-4"
$env:MODEL_API_KEY = "你的API密钥"
```

#### Windows (CMD)

```cmd
setx MODEL_BASE_URL "https://api.openai.com/v1"
setx MODEL_NAME "gpt-4"
setx MODEL_API_KEY "你的API密钥"
```

#### macOS/Linux (bash/zsh)

```bash
export MODEL_BASE_URL="https://api.openai.com/v1"
export MODEL_NAME="gpt-4"
export MODEL_API_KEY="你的API密钥"
```

### 3. 开始使用

```bash
# 交互式聊天模式
workh chat

# 完整 TUI 模式
workh tui

# 单次提问（非交互模式）
workh ask "如何用Python写一个冒泡排序？"

# 指定模型
workh chat --model gpt-4
```

## 配置说明

### 环境变量（推荐）

| 环境变量 | 默认值 | 说明 |
|---------|--------|------|
| `MODEL_BASE_URL` | `https://api.openai.com/v1` | API 基础地址 |
| `MODEL_NAME` | `gpt-4` | 模型名称 |
| `MODEL_API_KEY` | 无 | API 密钥（必须设置） |

### 配置文件

配置文件支持 JSON 和 YAML 格式：

```json
{
  "base_url": "https://api.openai.com/v1",
  "model": "gpt-4",
  "api_key": "你的API密钥",
  "max_tokens": 4096,
  "temperature": 0.7
}
```

### 配置文件查找顺序

助手会按以下顺序查找配置文件：

1. `./.workh.json`（当前目录）
2. `./.workh.yaml`（当前目录）
3. `~/.config/workh/config.json`
4. `~/.config/workh/config.yaml`
5. `~/.workh.json`

环境变量优先级高于配置文件。

## 命令说明

### 聊天模式命令

- `/help` - 显示可用命令
- `/quit` 或 `/exit` - 退出助手
- `/clear` - 清除对话历史
- `/model` - 显示当前模型
- `/history` - 显示对话历史
- `/tools` - 显示可用工具列表

## 可用工具

AI 助手可以使用以下工具来帮助你完成任务：

| 工具名称 | 说明 |
|---------|------|
| `read_file` | 读取文件内容 |
| `write_file` | 写入内容到文件 |
| `list_directory` | 列出目录内容 |
| `execute_python` | 执行 Python 代码 |
| `search_files` | 搜索匹配模式的文件 |

## 架构说明

### 核心组件

```
src/ai_assistant_cli/
├── __init__.py
├── main.py          # CLI 入口点
├── config.py        # 配置管理
├── agent.py         # LangGraph Agent 核心
├── graph.py         # LangGraph 工作流定义
├── llm_langchain.py # LangChain LLM 集成
├── chat.py          # 交互式聊天模式
├── tools/           # 工具系统
│   └── __init__.py  # 所有工具定义
└── tui/
    ├── __init__.py
    └── app.py       # Textual TUI 应用
```

### 技术栈

- **LangChain**: LLM 抽象层和工具集成
- **LangGraph**: 状态图工作流引擎，支持条件分支和循环
- **OpenAI SDK**: 底层 API 调用
- **Textual**: TUI 界面框架
- **Rich**: 终端富文本渲染
- **Prompt Toolkit**: 交互式命令行输入

### 工作流图

```
用户输入
   ↓
[Agent 节点] ← 调用 LLM 判断是否需要工具
   ↓
条件判断
 ├─ 需要工具 → [Tools 节点] → 执行工具 → 返回 Agent
 └─ 不需要工具 → [Format 节点] → 返回响应
```

## 开发

```bash
# 运行测试
pytest

# 格式化代码
black src/ tests/

# 代码检查
ruff check src/ tests/

# 类型检查
mypy src/
```

## 开发路线

### 第一阶段（当前）
- [x] 基础 CLI 结构
- [x] 配置管理（环境变量 + 配置文件）
- [x] LangChain LLM 抽象集成
- [x] LangGraph 工作流引擎
- [x] 工具调用系统
- [x] Agent 状态管理
- [x] 交互式聊天模式
- [x] 基础 TUI 界面

### 第二阶段（计划中）
- [ ] 多模型提供商支持
- [ ] 会话持久化管理
- [ ] 更丰富的工具集
- [ ] 自定义命令
- [ ] 流式响应优化

### 第三阶段（未来）
- [ ] LSP 集成
- [ ] 插件架构
- [ ] 记忆管理
- [ ] 多 Agent 协作
- [ ] 自动压缩对话

## 许可证

MIT
