#!/usr/bin/env python3
"""
Git Weekly Report Agent
基于 Microsoft Agent Framework RC6 的 Git 周报自动生成工具

功能：
  输入任务（仓库路径、天数范围）
  → Agent 调用工具获取 Git 提交记录和统计数据
  → Agent 将原始记录转化为专业周报
  → 输出 Markdown 格式周报并保存
"""

import asyncio
import os
import subprocess
import sys
import warnings
from datetime import datetime, timedelta
from typing import Annotated

from dotenv import load_dotenv
from pydantic import Field

warnings.filterwarnings("ignore")


# ─────────────────────────────────────────────
# 工具函数：获取 Git 提交记录
# ─────────────────────────────────────────────
def get_git_commit_logs(
    repo_path: Annotated[str, Field(description="Git 仓库路径，默认为当前目录")] = ".",
    days: Annotated[int, Field(description="获取过去 N 天的提交记录")] = 7,
) -> str:
    """获取指定路径下过去 N 天的 Git 提交记录。

    Args:
        repo_path: Git 仓库路径，默认当前目录
        days: 获取过去 N 天的记录，默认 7 天

    Returns:
        格式化的提交记录字符串
    """
    since_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    try:
        cmd = [
            "git",
            "-C",
            repo_path,
            "log",
            f"--since={since_date}",
            "--oneline",
            "--pretty=format:%s (%ad)",
            "--date=short",
        ]
        # 使用 utf-8 编码避免 Windows GBK 问题
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
            errors="replace",
        )
        if result.stdout:
            return f"过去 {days} 天的提交记录（自 {since_date} 起）：\n{result.stdout}"
        return "这段时间内没有提交记录。"
    except subprocess.CalledProcessError as e:
        return f"获取 Git 日志失败: {e.stderr}"
    except Exception as e:
        return f"获取 Git 日志失败: {str(e)}"


def get_git_stats(
    repo_path: Annotated[str, Field(description="Git 仓库路径")] = ".",
    days: Annotated[int, Field(description="统计过去 N 天的数据")] = 7,
) -> str:
    """获取过去 N 天的提交统计数据。

    Args:
        repo_path: Git 仓库路径
        days: 统计过去 N 天

    Returns:
        统计数据字符串
    """
    since_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
    try:
        # 获取提交数量
        count_cmd = [
            "git",
            "-C",
            repo_path,
            "log",
            f"--since={since_date}",
            "--oneline",
        ]
        count_result = subprocess.run(
            count_cmd,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
            errors="replace",
        )
        commit_count = (
            len(count_result.stdout.strip().split("\n"))
            if count_result.stdout.strip()
            else 0
        )

        # 获取文件变更统计
        stats_cmd = [
            "git",
            "-C",
            repo_path,
            "log",
            f"--since={since_date}",
            "--numstat",
            "--pretty=format:",
        ]
        stats_result = subprocess.run(
            stats_cmd,
            capture_output=True,
            text=True,
            check=True,
            encoding="utf-8",
            errors="replace",
        )

        # 解析统计数据
        lines_added = 0
        lines_deleted = 0
        files_changed = set()

        for line in stats_result.stdout.strip().split("\n"):
            if line.strip():
                parts = line.split("\t")
                if len(parts) >= 3:
                    try:
                        added = int(parts[0]) if parts[0] != "-" else 0
                        deleted = int(parts[1]) if parts[1] != "-" else 0
                        lines_added += added
                        lines_deleted += deleted
                        files_changed.add(parts[2])
                    except ValueError:
                        pass

        return (
            f"过去 {days} 天统计：\n"
            f"- 提交次数: {commit_count}\n"
            f"- 新增行数: {lines_added}\n"
            f"- 删除行数: {lines_deleted}\n"
            f"- 变更文件数: {len(files_changed)}"
        )
    except Exception as e:
        return f"获取统计数据失败: {str(e)}"


# ─────────────────────────────────────────────
# Git 周报生成系统
# ─────────────────────────────────────────────
class GitWeeklyReportSystem:
    """基于 Microsoft Agent Framework RC6 的 Git 周报生成系统"""

    def __init__(self):
        self._setup_chat_client()

    def _setup_chat_client(self):
        """设置 OpenAI 兼容的 Chat Client

        使用 OpenAIChatCompletionClient（Chat Completions API），
        而非 OpenAIChatClient（Responses API），以兼容本地模型。
        """
        from agent_framework.openai import OpenAIChatCompletionClient

        # 环境变量名称（按优先级）：
        # - OPENAI_CHAT_MODEL 或 OPENAI_MODEL 用于模型名称
        # - OPENAI_API_KEY 用于 API 密钥
        # - OPENAI_BASE_URL 用于自定义端点
        model = os.getenv("OPENAI_CHAT_MODEL") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        base_url = os.getenv("OPENAI_BASE_URL")
        api_key = os.getenv("OPENAI_API_KEY", "sk-placeholder")

        if base_url:
            print(f"使用自定义模型端点: {base_url}")
            print(f"模型: {model}")
            self.chat_client = OpenAIChatCompletionClient(
                model=model,
                base_url=base_url,
                api_key=api_key,
            )
        else:
            print(f"使用 OpenAI 官方 API，模型: {model}")
            self.chat_client = OpenAIChatCompletionClient(
                model=model,
                api_key=api_key,
            )

    async def generate_report(
        self,
        repo_path: str = ".",
        days: int = 7,
        extra_info: str = "",
    ) -> str:
        """生成 Git 周报

        Args:
            repo_path: Git 仓库路径
            days: 统计过去 N 天
            extra_info: 额外补充信息

        Returns:
            生成的周报内容
        """
        from agent_framework import Agent

        # 创建周报专家 Agent，配备工具
        report_agent = Agent(
            name="Report_Specialist",
            client=self.chat_client,
            instructions="""你是一个擅长写周报的职场专家。
你的任务是将原始的代码提交记录（Commit Logs）转化为一份结构清晰、语言专业的周报。

要求：
1. 将提交记录分类为：【新功能开发】、【问题修复与优化】、【常规维护】三大类
2. 将口语化的提交记录转化为专业描述：
   - 'fix bug' → '修复了系统运行过程中的异常问题，提升了稳定性'
   - 'add feature' → '完成了新功能模块的开发与测试工作'
   - 'update docs' → '更新了项目技术文档，补充了关键接口说明'
   - 'refactor' → '优化了代码结构，提升了可维护性'
3. 突出工作价值和成果，使用主动语态
4. 使用 Markdown 格式输出，包含摘要和分类详情
5. 语言简洁专业，避免冗长""",
            tools=[get_git_commit_logs, get_git_stats],
        )

        # 构建任务提示
        task_prompt = f"""请帮我生成一份专业的周报，基于以下信息：

1. 获取仓库路径 '{repo_path}' 过去 {days} 天的 Git 提交记录
2. 获取对应的统计数据

{f'额外补充信息：{extra_info}' if extra_info else ''}

请调用工具获取数据后，合成一份结构清晰的 Markdown 周报。
周报格式要求：
- 标题：本周工作总结
- 工作摘要（3-5 句话概述核心成果）
- 分类详情（按三类分别列出）
- 数据统计（提交次数、代码行变化）"""

        print("\n正在生成周报...")
        print("=" * 60)

        # 运行 Agent
        result = await self._run_agent(report_agent, task_prompt)

        print("=" * 60)
        return result

    async def _run_agent(self, agent, prompt: str) -> str:
        """运行 Agent 并流式打印输出"""
        try:
            # 使用流式输出
            chunks: list[str] = []
            async for update in agent.run(prompt, stream=True):
                if hasattr(update, "text") and update.text:
                    chunks.append(update.text)
                    # 处理 Windows GBK 编码问题
                    try:
                        print(update.text, end="", flush=True)
                    except UnicodeEncodeError:
                        safe_text = update.text.encode("gbk", errors="replace").decode("gbk")
                        print(safe_text, end="", flush=True)

            print()  # 结尾换行
            return "".join(chunks)

        except Exception as e:
            print(f"\n运行出错: {e}")
            import traceback
            traceback.print_exc()
            return ""

    async def interactive_mode(self):
        """交互式运行模式"""
        print("\n" + "=" * 60)
        print("Git 周报生成系统 (Microsoft Agent Framework RC6)")
        print("=" * 60)

        while True:
            print("\n请选择操作：")
            print("  1. 生成周报（默认：当前目录，过去 7 天）")
            print("  2. 自定义参数生成周报")
            print("  3. 退出")

            choice = input("\n请输入选项 (1/2/3): ").strip()

            if choice == "3" or choice.lower() in ("quit", "exit", "q"):
                print("再见！")
                break

            if choice == "1":
                report = await self.generate_report()
                if report:
                    self._save_report(report)

            elif choice == "2":
                repo_path = input("请输入 Git 仓库路径 (默认当前目录): ").strip() or "."
                days_str = input("请输入统计天数 (默认 7 天): ").strip()
                days = int(days_str) if days_str.isdigit() else 7
                extra_info = input("请输入额外补充信息 (可选): ").strip()

                report = await self.generate_report(repo_path, days, extra_info)
                if report:
                    self._save_report(report)

            else:
                print("无效选项，请重新选择")

    def _save_report(self, content: str):
        """保存周报到本地文件"""
        reports_dir = os.path.join(os.path.dirname(__file__), "reports")
        os.makedirs(reports_dir, exist_ok=True)

        filename = f"weekly_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(reports_dir, filename)

        try:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            print(f"\n周报已保存至: {filepath}")
        except Exception as e:
            print(f"保存失败: {e}")


async def main():
    """主函数"""
    load_dotenv()

    print("=" * 60)
    print("Git 周报生成系统 - 配置检查")
    print("=" * 60)

    base_url = os.getenv("OPENAI_BASE_URL")
    model = os.getenv("OPENAI_CHAT_MODEL") or os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    if base_url:
        print(f"使用 OpenAI 兼容模型端点")
        print(f"   端点: {base_url}")
        print(f"   模型: {model}")
        if not os.getenv("OPENAI_API_KEY"):
            print("未设置 OPENAI_API_KEY（某些本地模型可能不需要）")
    else:
        if not os.getenv("OPENAI_API_KEY"):
            print("请设置 OPENAI_API_KEY 环境变量")
            print("   或设置 OPENAI_BASE_URL 使用本地/兼容模型")
            return
        print(f"使用 OpenAI 官方 API，模型: {model}")

    print("=" * 60)

    system = GitWeeklyReportSystem()
    await system.interactive_mode()


if __name__ == "__main__":
    asyncio.run(main())