"""
测试上下文管理器
"""

import pytest
from react_agent.core.context_manager import TAOStep, ContextManager


class TestTAOStep:
    """测试 TAO 步骤"""

    def test_create_step(self):
        step = TAOStep(thought="想法", action="工具[参数]", observation="结果")
        assert step.thought == "想法"
        assert step.action == "工具[参数]"
        assert step.observation == "结果"

    def test_default_values(self):
        step = TAOStep()
        assert step.thought == ""
        assert step.action == ""
        assert step.observation == ""


class TestContextManager:
    """测试上下文管理器"""

    def test_add_step(self):
        ctx = ContextManager()
        step = TAOStep(thought="t", action="a", observation="o")
        ctx.add_step(step)
        assert len(ctx.steps) == 1
        assert ctx.step_count == 1

    def test_multiple_steps(self):
        ctx = ContextManager()
        for i in range(5):
            ctx.add_step(TAOStep(thought=f"t{i}", action=f"a{i}", observation=f"o{i}"))
        assert len(ctx.steps) == 5
        assert ctx.step_count == 5

    def test_trim_when_exceeding_max(self):
        """测试超过最大步数时自动裁剪"""
        ctx = ContextManager(max_steps=3, keep_recent=2)

        for i in range(4):
            ctx.add_step(TAOStep(thought=f"t{i}", action=f"a{i}", observation=f"o{i}"))

        # 应该只保留最近2步
        assert len(ctx.steps) == 2
        # 但总步数包含被裁剪的
        assert ctx.step_count > 2

    def test_trajectory_text(self):
        ctx = ContextManager()
        ctx.add_step(TAOStep(thought="想一下", action="tool[x]", observation="结果x"))
        text = ctx.get_trajectory_text()
        assert "想一下" in text
        assert "tool[x]" in text
        assert "结果x" in text

    def test_reset(self):
        ctx = ContextManager()
        ctx.add_step(TAOStep(thought="t", action="a", observation="o"))
        ctx.reset()
        assert len(ctx.steps) == 0
        assert ctx.step_count == 0

    def test_summary_after_trim(self):
        """测试裁剪后是否生成摘要"""
        ctx = ContextManager(max_steps=3, keep_recent=2)
        for i in range(4):
            ctx.add_step(TAOStep(thought=f"t{i}", action=f"a{i}", observation=f"o{i}"))

        text = ctx.get_trajectory_text()
        assert "早期推理摘要" in text

    def test_summary_accumulates_across_trims(self):
        """多次裁剪时摘要应累积，且总步数保持准确"""
        ctx = ContextManager(max_steps=4, keep_recent=2)
        for i in range(8):
            ctx.add_step(TAOStep(thought=f"t{i}", action=f"a{i}", observation=f"o{i}"))

        # 第二次裁剪后，最早的步骤 a0 仍应保留在摘要中
        assert "步骤1" in ctx._summary
        assert "a0" in ctx._summary
        # 总步数应等于实际添加的步骤数
        assert ctx.step_count == 8
