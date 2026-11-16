import json
from pathlib import Path

from agents import Agent, Runner

from providers.factory import get_model
from parsers.json_parser import extract_json_object

from schemas.modeler_input import ModelerInput
from schemas.subproblem_plan import SubproblemPlan

from tools.state_manager import save_schema_output


ROOT = Path(__file__).resolve().parent.parent

PROMPT_PATH = (
    ROOT
    / "prompts"
    / "modeler.txt"
)

MODELER_PROMPT = PROMPT_PATH.read_text(
    encoding="utf-8"
)


# =========================
# 创建 Modeler Agent
# =========================

def get_modeler_agent():

    return Agent(
        name="CUMCM Modeler",
        instructions=MODELER_PROMPT,
        model=get_model("deepseek"),
    )


# =========================
# 构造 Modeler 任务
# =========================

def build_modeler_task(
    modeler_input: ModelerInput,
) -> str:

    schema = (
        SubproblemPlan
        .model_json_schema()
    )

    input_json = (
        modeler_input
        .model_dump_json(
            indent=2
        )
    )

    schema_json = json.dumps(
        schema,
        ensure_ascii=False,
        indent=2
    )

    return f"""
========== ModelerInput ==========

{input_json}


========== SubproblemPlan JSON Schema ==========

{schema_json}


请根据以上子问题信息，
生成该子问题的数学建模方案。

要求：

1. 最终只返回一个 JSON 对象。
2. 必须严格符合 SubproblemPlan Schema。
3. 不得添加 Schema 中不存在的字段。
4. 不得重复输出同一个 JSON 字段。
5. 每个 JSON key 只能出现一次。
6. components 中列出的模块必须具有对应的非空计划对象。
7. components 中未列出的模块应保持为 null。
8. 不得同时出现：
   - components 中包含 fitting
   - 但 fitting 为 null
9. 不得同时出现：
   - components 中包含 mechanism
   - 但 mechanism 为 null
10. 不得同时出现：
   - components 中包含 optimization
   - 但 optimization 为 null
11. 不得同时出现：
   - components 中包含 prediction
   - 但 prediction 为 null
12. 不得同时出现：
   - components 中包含 simulation
   - 但 simulation 为 null
13. 不得同时出现：
   - components 中包含 evaluation
   - 但 evaluation 为 null
14. 所有字符串必须完整闭合。
15. 所有数组和对象必须完整闭合。
16. 不要输出 Markdown。
17. 不要输出 ```json。
18. 不要输出 JSON 之外的说明文字。
"""


# =========================
# 构造修复任务
# =========================

def build_retry_task(
    original_task: str,
    raw_output: str,
    error: Exception,
) -> str:

    return f"""
你上一轮输出的 SubproblemPlan 无法通过程序解析或 Schema 校验。

你的任务不是重新设计数学方案，
而是修复上一轮 JSON 中的格式错误或 Schema 冲突。

========== 原始任务 ==========

{original_task}


========== 上一轮输出 ==========

{raw_output}


========== 当前错误 ==========

{error}


请基于上一轮结果进行最小修改。

严格要求：

1. 不得重新设计原有数学方案。
2. 不得改变 strategy_summary 的核心含义。
3. 不得改变已经确定的建模方向。
4. 不得虚构新的数据或计算结果。
5. 不得新增 Schema 中不存在的字段。
6. 不得删除 Schema 中已有字段。
7. 每个 JSON key 只能出现一次。
8. 严禁重复字段，例如：
   "fitting": {{...}}
   后面再次出现
   "fitting": null
9. components 中包含的模块，其对应字段必须为非空对象。
10. components 中不包含的模块，其对应字段应为 null。
11. 不得使 components 与模块字段互相矛盾。
12. 如果上一轮已有合法的 mechanism / fitting / optimization 等内容，必须保留。
13. 只允许修复导致 JSON 或 Schema 校验失败的部分。
14. 所有字符串必须完整闭合。
15. 所有数组必须完整闭合。
16. 所有对象必须完整闭合。
17. JSON 中不得存在尾随逗号。
18. 只输出一个完整 JSON 对象。
19. 不要输出 Markdown。
20. 不要输出 ```json。
21. 不要输出任何解释文字。
22. 修复后必须严格符合原始 SubproblemPlan Schema。

特别注意：

如果：

components = ["mechanism", "fitting"]

那么必须满足：

mechanism != null
fitting != null

并且：

optimization = null
prediction = null
simulation = null
evaluation = null

除非这些模块也明确出现在 components 中。
"""


# =========================
# 运行 Modeler
# =========================

def run_modeler(
    modeler_input: ModelerInput,
) -> SubproblemPlan:

    agent = get_modeler_agent()

    original_task = build_modeler_task(
        modeler_input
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
            f"Modeler执行："
            f"{attempt}/{max_retries}"
        )

        print(
            "========================================"
        )

        result = Runner.run_sync(
            agent,
            task,
        )

        raw_output = result.final_output

        print(
            "\n"
            "========== Modeler 原始输出 =========="
        )

        print(
            raw_output
        )

        try:

            # =========================
            # 提取 JSON
            # =========================

            json_text = extract_json_object(
                raw_output
            )

            print(
                "\n"
                "========== Parser 提取结果 =========="
            )

            print(
                json_text
            )

            # =========================
            # Schema 验证
            # =========================

            plan = (
                SubproblemPlan
                .model_validate_json(
                    json_text
                )
            )

            # =========================
            # 保存
            # =========================

            save_schema_output(
                f"{plan.subproblem_id}_subproblem_plan",
                plan
            )

            print(
                "\n"
                "Modeler JSON解析成功"
            )

            return plan

        except Exception as exc:

            last_error = exc

            print(
                "\n"
                "========== Modeler 输出解析失败 =========="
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

            if attempt >= max_retries:

                break

            task = build_retry_task(
                original_task=original_task,
                raw_output=raw_output,
                error=exc,
            )

            print(
                "\n"
                "Modeler 将修复上一轮 JSON..."
            )

    raise RuntimeError(
        f"Modeler 连续 "
        f"{max_retries} 次输出无效 JSON。"
        f"最后错误：{last_error}"
    )