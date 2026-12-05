"""
课程 01：TAO 循环基础

本课演示 ReAct 框架的核心概念 —— TAO 三元组（思维-行动-观察）。
通过手动构建 TAO 步骤，理解 ReAct 推理过程的基本结构。

运行方式：
    cd react_agent
    python -m lessons.lesson_01_basic_tao.main
"""

import sys
import os

# 将项目根目录加入路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from react_agent.core.context_manager import TAOStep, ContextManager
from react_agent.utils.display import display_tao_step, display_trajectory_table
from react_agent.utils.logger import console, log_info, log_success


def main():
    """课程 01 主函数：手动构建 TAO 循环"""

    console.rule("[bold magenta]课程 01：TAO 循环基础[/bold magenta]")
    log_info("本课将手动构建 TAO 三元组，帮助你理解 ReAct 的推理过程\n")

    # ========== 第一部分：创建 TAO 步骤 ==========
    log_info("📖 第一部分：创建单个 TAO 步骤")
    print()

    # 模拟一个航班查询场景
    step1 = TAOStep(
        thought="用户想查询从北京到上海的航班，我需要调用航班查询工具。",
        action="flight_search[origin=北京, destination=上海]",
        observation="找到3个航班：\n  1. CA1234 08:00-10:30 ¥680\n  2. MU5678 12:00-14:30 ¥520\n  3. CZ9012 18:00-20:30 ¥450",
    )
    display_tao_step(step1, 1)

    step2 = TAOStep(
        thought="找到了3个航班，最便宜的是 CZ9012（¥450），最早的是 CA1234。我可以将信息整理后告诉用户。",
        action="finish[为您找到3个北京→上海的航班：CA1234(¥680)、MU5678(¥520)、CZ9012(¥450)。推荐最经济的 CZ9012。]",
        observation="任务完成",
    )
    display_tao_step(step2, 2)

    # ========== 第二部分：使用 ContextManager ==========
    print()
    log_info("📖 第二部分：使用 ContextManager 管理轨迹")
    print()

    ctx = ContextManager(max_steps=5, keep_recent=2)
    ctx.add_step(step1)
    ctx.add_step(step2)

    log_info(f"当前轨迹步数: {ctx.step_count}")
    print()

    # 展示轨迹表格
    display_trajectory_table(ctx.steps)

    # ========== 第三部分：演示自动裁剪 ==========
    print()
    log_info("📖 第三部分：演示轨迹自动裁剪")
    print()

    # 创建一个新的管理器，模拟多步推理
    ctx2 = ContextManager(max_steps=4, keep_recent=2)

    steps = [
        TAOStep(
            thought="需要查询天气",
            action="weather[city=北京]",
            observation="北京：晴，25°C",
        ),
        TAOStep(
            thought="北京是晴天，再查上海",
            action="weather[city=上海]",
            observation="上海：多云，28°C",
        ),
        TAOStep(
            thought="两个城市天气都不错，再查广州",
            action="weather[city=广州]",
            observation="广州：阵雨，32°C",
        ),
        TAOStep(
            thought="广州在下雨，综合来看北京天气最好",
            action="finish[三城天气：北京晴25°C、上海多云28°C、广州阵雨32°C。北京最适合出行。]",
            observation="任务完成",
        ),
    ]

    for i, step in enumerate(steps, 1):
        ctx2.add_step(step)
        log_info(f"添加步骤 {i}，当前保存 {len(ctx2.steps)} 步")

    # 第5步触发裁剪
    extra_step = TAOStep(
        thought="额外步骤",
        action="search[额外查询]",
        observation="额外结果",
    )
    ctx2.add_step(extra_step)
    log_info(f"添加第5步后，保存 {len(ctx2.steps)} 步（触发了裁剪）")
    print()

    # 展示裁剪后的轨迹
    trajectory = ctx2.get_trajectory_text()
    console.print("[dim]裁剪后的轨迹文本：[/dim]")
    console.print(trajectory)

    # 展示裁剪后的上下文和摘要
    console.print("\n[bold magenta]=== 裁剪后的上下文 ===[/bold magenta]")
    display_trajectory_table(ctx2.steps)
    console.print("\n[bold magenta]=== 裁剪后的摘要 ===[/bold magenta]")
    console.print(ctx2._summary)

    print()
    log_success("课程 01 完成！你已经理解了 TAO 三元组和上下文管理的基本概念。")
    log_info("下一课：课程 02 - 工具系统")


if __name__ == "__main__":
    main()
