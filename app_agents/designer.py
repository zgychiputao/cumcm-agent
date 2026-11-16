import json
from pathlib import Path

from agents import Agent, Runner

from providers.factory import get_model
from parsers.json_parser import extract_json_object

from schemas.problem_analysis import Subproblem
from schemas.subproblem_plan import SubproblemPlan
from schemas.plan import Plan

from tools.state_manager import save_schema_output


ROOT = Path(__file__).resolve().parent.parent

PROMPT_PATH = (
    ROOT
    / "prompts"
    / "designer.txt"
)

DESIGNER_PROMPT = PROMPT_PATH.read_text(
    encoding="utf-8"
)


# =========================
# 创建 Designer Agent
# =========================

def get_designer_agent():

    return Agent(
        name="CUMCM Solution Designer",
        instructions=DESIGNER_PROMPT,
        model=get_model("deepseek"),
    )


# =========================
# 构造 Designer 输入
# =========================

def build_designer_task(
    subproblem: Subproblem,
    subproblem_plan: SubproblemPlan,
    check_result: dict,
) -> str:

    schema = Plan.model_json_schema()

    subproblem_json = (
        subproblem.model_dump_json(
            indent=2
        )
    )

    plan_json = (
        subproblem_plan.model_dump_json(
            indent=2
        )
    )

    check_json = json.dumps(
        check_result,
        ensure_ascii=False,
        indent=2
    )

    schema_json = json.dumps(
        schema,
        ensure_ascii=False,
        indent=2
    )

    return f"""
========== Subproblem ==========

{subproblem_json}


========== SubproblemPlan ==========

{plan_json}


========== CheckResult ==========

{check_json}


========== Plan JSON Schema ==========

{schema_json}


请综合以上信息生成最终解题方案。

要求：

1. 最终只返回一个 JSON 对象。
2. 必须严格符合 Plan Schema。
3. 不得添加 Schema 中不存在的字段。
4. 不得虚构 CheckResult 中没有出现的计算结果。
5. Coder 尚未正式完成的内容保持为空。
6. coder_tasks、required_figures、required_tables 等字段必须反映后续真正需要完成的任务。
7. 所有字符串必须使用完整闭合的双引号。
8. 所有数组和对象必须完整闭合。
9. 不要输出 Markdown 代码块。
10. 不要输出 JSON 之外的解释文字。
"""


# =========================
# 构造 JSON 修复任务
# =========================

def build_retry_task(
    original_task: str,
    raw_output: str,
    error: Exception,
) -> str:

    return f"""
你上一轮输出的 Plan JSON 无法被程序正确解析。

你的任务不是重新设计方案，
而是修复上一轮输出中的 JSON 格式错误或 Schema 校验错误。

========== 原始任务 ==========

{original_task}


========== 上一轮输出 ==========

{raw_output}


========== 当前错误 ==========

{error}


请基于上一轮输出进行修复。

严格要求：

1. 只允许修复 JSON 格式错误或 Schema 不匹配问题。
2. 不得重新设计数学方案。
3. 不得修改原有数学模型。
4. 不得修改原有 solution_strategy。
5. 不得修改原有 solution_steps 的含义。
6. 不得修改原有 coder_tasks 的任务含义。
7. 不得虚构新的 CheckResult。
8. 不得新增 Plan Schema 中不存在的字段。
9. 不得删除 Plan Schema 中已有字段。
10. 不得随意修改原字段的数据类型。
11. 如果某字段为空，保持为空，不得自行补充虚构内容。
12. 所有字符串必须使用完整闭合的双引号。
13. 所有数组必须完整闭合。
14. 所有对象必须完整闭合。
15. JSON 中不得存在尾随逗号。
16. 只输出一个完整 JSON 对象。
17. 不要输出 Markdown。
18. 不要输出 ```json。
19. 不要输出解释、说明或其他文字。
20. 修复后必须严格符合原始 Plan JSON Schema。

重点：

请尽可能保留上一轮 JSON 的全部字段和值，
仅对导致 JSON 无法解析或无法通过 Schema 验证的部分进行最小修改。
"""


# =========================
# 运行 Designer
# =========================

def run_designer(
    subproblem: Subproblem,
    subproblem_plan: SubproblemPlan,
    check_result: dict,
) -> Plan:

    agent = get_designer_agent()

    original_task = build_designer_task(
        subproblem,
        subproblem_plan,
        check_result,
    )

    task = original_task

    max_retries = 3

    last_error = None

    for attempt in range(
        1,
        max_retries + 1
    ):

        print(
            "\n"
            "========================================"
        )

        print(
            f"Designer执行："
            f"{attempt}/{max_retries}"
        )

        print(
            "========================================"
        )

        result = Runner.run_sync(
            agent,
            task,
        )

        raw_output = (
            result.final_output
        )

        print(
            "\n"
            "========== Designer 原始输出 =========="
        )

        print(
            raw_output
        )

        try:

            # =========================
            # 提取 JSON
            # =========================

            json_text = (
                extract_json_object(
                    raw_output
                )
            )

            print(
                "\n"
                "========== Designer Parser结果 =========="
            )

            print(
                json_text
            )

            # =========================
            # Pydantic Schema验证
            # =========================

            plan = (
                Plan.model_validate_json(
                    json_text
                )
            )

            # =========================
            # 保存 Plan
            # =========================

            save_schema_output(
                f"{plan.subproblem_id}_plan",
                plan
            )

            print(
                "\n"
                "Designer JSON解析成功"
            )

            return plan

        except Exception as exc:

            last_error = exc

            print(
                "\n"
                "========== Designer 输出解析失败 =========="
            )

            print(
                f"第 {attempt} 次失败"
            )

            print(
                f"错误类型："
                f"{type(exc).__name__}"
            )

            print(
                f"错误信息："
                f"{exc}"
            )

            # =========================
            # 最后一次失败
            # =========================

            if attempt >= max_retries:

                break

            # =========================
            # 构造下一轮修复任务
            # =========================

            task = build_retry_task(
                original_task=original_task,
                raw_output=raw_output,
                error=exc,
            )

            print(
                "\n"
                "Designer 将修复上一轮 JSON..."
            )

    # =========================
    # 连续多次失败
    # =========================

    raise RuntimeError(
        f"Designer 连续 "
        f"{max_retries} 次输出无效 JSON。"
        f"最后错误：{last_error}"
    )