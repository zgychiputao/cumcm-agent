from pathlib import Path

from agents import Agent, Runner

from providers.factory import get_model

from tools.file_tools import read_file
from tools.pdf_tools import (
    get_pdf_page_count,
    read_pdf_page,
    render_pdf_page,
    extract_pdf_images,
)

from schemas.problem_analysis import ProblemAnalysis
from parsers.json_parser import extract_json_object


# =========================
# Analyst Prompt
# =========================

PROMPT_PATH = (
    Path(__file__).resolve().parent.parent
    / "prompts"
    / "analyst.txt"
)


ANALYST_PROMPT = PROMPT_PATH.read_text(
    encoding="utf-8"
)


# =========================
# 创建 Analyst Agent
# =========================

def get_analyst_agent():

    return Agent(
        name="CUMCM Problem Analyst",

        instructions=ANALYST_PROMPT,

        model=get_model("deepseek"),

        tools=[
            read_file,

            get_pdf_page_count,
            read_pdf_page,

            render_pdf_page,
            extract_pdf_images,
        ],
    )


# =========================
# Analyst 主入口
# =========================

def run_analyst(
    problem_file: str | Path,
) -> ProblemAnalysis:

    # =========================
    # 获取原始题目文件
    # =========================

    problem_file = Path(
        problem_file
    ).resolve()


    if not problem_file.is_file():

        raise FileNotFoundError(
            f"题目文件不存在：{problem_file}"
        )


    # =========================
    # 创建 Analyst
    # =========================

    agent = get_analyst_agent()


    # =========================
    # 给 Analyst 原始题目
    # =========================

    task = f"""
你需要分析下面这道数学建模题目。

原始题目文件：

{problem_file}

你必须直接读取原始题目文件，并自行获取完成题目分析所需要的全部信息。

如果题目是普通文本文件，可以使用文件读取工具。

如果题目是 PDF：

1. 首先获取 PDF 总页数；
2. 读取所有与题目有关的正文；
3. 如果页面包含图片、示意图、坐标图、表格或其他视觉信息，
   应根据需要查看对应 PDF 页面或原始图片；
4. 必须综合题目原始文字和原始视觉信息进行分析；
5. 不得根据文件名、占位符或不完整文本猜测图片内容；
6. 不得遗漏图片中对题目条件、变量、约束或问题含义有影响的信息。

在完整读取原始题目信息之后，
再进行问题拆分、变量识别、约束识别、
数据需求分析以及各问题依赖关系分析。

Analyst 只负责分析题目，
不要选择具体数学模型，
不要设计具体求解算法。

最终严格按照 ProblemAnalysis schema
输出 JSON。
""".strip()


    # =========================
    # 执行 Analyst
    # =========================

    result = Runner.run_sync(
        agent,
        task,
    )


    raw_output = result.final_output


    # =========================
    # 输出原始结果
    # =========================

    print(
        "========== Analyst 原始输出 =========="
    )

    print(raw_output)


    # =========================
    # JSON 提取
    # =========================

    json_text = extract_json_object(
        raw_output
    )


    print(
        "\n========== Analyst Parser结果 =========="
    )

    print(json_text)


    # =========================
    # Schema 校验
    # =========================

    analysis = (
        ProblemAnalysis
        .model_validate_json(
            json_text
        )
    )


    # =========================
    # 保存 State
    # =========================

    from tools.state_manager import (
        save_schema_output
    )


    save_schema_output(
        "problem_analysis",
        analysis
    )


    return analysis