# 项目规则

## 依赖安装（重要）

安装 pip 依赖时，必须使用虚拟环境 `./venv/`：

```powershell
.\venv\Scripts\Activate.ps1
pip install -e .          # 安装依赖
pip install -e ".[dev]"   # 安装开发依赖
```

## 技术栈

LangChain + LangGraph | Click | Rich | Textual | OpenAI SDK

## 开发规范

- 格式化：`black src/ tests/`
- 检查：`ruff check src/ tests/`
- 类型：`mypy src/`
- 测试：`pytest`

## 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MODEL_BASE_URL` | `https://api.openai.com/v1` | API 地址 |
| `MODEL_NAME` | `gpt-4` | 模型名称 |
| `MODEL_API_KEY` | 无 | API 密钥（必须） |

## 架构概要

```
src/ai_assistant_cli/
├── main.py          # CLI 入口
├── agent.py         # Agent 核心
├── graph.py         # 工作流
├── llm_langchain.py # LLM 集成
├── chat.py          # 聊天模式
├── tools/           # 工具系统
└── tui/app.py       # TUI 界面
```

工作流：用户输入 → Agent → (工具 → Agent)* → 响应
