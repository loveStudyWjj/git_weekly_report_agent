# Git Weekly Report Agent

基于 Microsoft Agent Framework RC6 的 Git 周报自动生成工具。

## 功能特性

- 🔧 **自动获取 Git 记录** - 调用工具获取指定时间范围的提交记录
- 📊 **统计数据汇总** - 自动统计提交次数、代码行变化、文件变更
- 📝 **专业周报生成** - 将口语化提交记录转化为专业职场表述
- 🏷️ **智能分类** - 自动分为【新功能开发】、【问题修复与优化】、【常规维护】
- 💾 **本地保存** - 生成的周报自动保存为 Markdown 文件

## 技术栈

- **Framework**: Microsoft Agent Framework RC6
- **LLM**: OpenAI API / 兼容端点（vLLM, Ollama 等）
- **Language**: Python 3.10+

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/your-username/git-weekly-report-agent.git
cd git-weekly-report-agent
```

### 2. 安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```env
# OpenAI 官方 API
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_CHAT_MODEL=gpt-4o-mini

# 或使用本地模型（Ollama/vLLM）
# OPENAI_BASE_URL=http://localhost:11434/v1
# OPENAI_CHAT_MODEL=llama3
```

### 4. 运行

```bash
python git_weekly_report_agent.py
```

## 使用方法

### 交互模式

```
============================================================
Git 周报生成系统 (Microsoft Agent Framework RC6)
============================================================

请选择操作：
  1. 生成周报（默认：当前目录，过去 7 天）
  2. 自定义参数生成周报
  3. 退出

请输入选项 (1/2/3): 1
```

### 输出示例

生成的周报格式：

```markdown
# 本周工作总结

## 工作摘要

本周完成了用户认证模块的开发，修复了若干系统稳定性问题，
更新了项目文档。整体代码质量持续提升，系统运行更加稳定。

## 新功能开发

- 完成了用户登录模块的开发与测试工作
- 实现了 JWT 认证机制，提升了系统安全性

## 问题修复与优化

- 修复了数据库连接池泄漏问题，提升了系统稳定性
- 优化了查询性能，响应时间缩短 30%

## 常规维护

- 更新了 API 接口文档
- 添加了单元测试用例

## 数据统计

- 提交次数: 12
- 新增行数: 856
- 删除行数: 234
- 变更文件数: 18
```

## 环境变量说明

| 变量名 | 说明 | 必填 |
|--------|------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥 | 使用官方 API 时必填 |
| `OPENAI_CHAT_MODEL` | 模型名称 | 否（默认 gpt-4o-mini） |
| `OPENAI_BASE_URL` | 自定义 API 端点 | 使用本地模型时填写 |

## 支持的模型端点

- **OpenAI 官方**: 无需设置 `OPENAI_BASE_URL`
- **Ollama**: `http://localhost:11434/v1`
- **vLLM**: `http://localhost:8000/v1`
- **其他兼容端点**: 任何 OpenAI 兼容的 API

## 项目结构

```
git-weekly-report-agent/
├── git_weekly_report_agent.py  # 主程序
├── requirements.txt            # 依赖列表
├── .env.example                # 环境变量示例
├── .gitignore                  # Git 忽略规则
├── LICENSE                     # 许可证
└── README.md                   # 项目文档
```

## 依赖

```
agent-framework>=1.0.0rc6
agent-framework-openai>=1.0.0rc6
python-dotenv>=1.0.0
pydantic>=2.0.0
```

## 常见问题

### Q: 提示 "获取 Git 日志失败"

确保当前目录是一个 Git 仓库，或指定正确的仓库路径。

### Q: 如何使用本地模型？

设置 `OPENAI_BASE_URL` 指向本地模型服务（如 Ollama），并设置对应的 `OPENAI_CHAT_MODEL`。

### Q: 生成的周报保存在哪里？

默认保存在 `reports/` 目录下，文件名格式为 `weekly_report_YYYYMMDD_HHMMSS.md`。

## License

MIT License

## Contributing

欢迎提交 Issue 和 Pull Request！