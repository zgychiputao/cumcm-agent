# app_agents/formatter.py

import sys
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# 项目根目录
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT)
)


# ============================================================
# 加载环境变量
# ============================================================

load_dotenv(
    ROOT / ".env",
    override=True,
)


# ============================================================
# 项目模块
# ============================================================

from agents import Agent, Runner

from providers.factory import get_model


# ============================================================
# 路径配置
# ============================================================

FORMATTER_PROMPT_PATH = (
    ROOT
    / "prompts"
    / "formatter.txt"
)

FORMATTER_SKILL_DIR = (
    ROOT
    / "skills"
    / "formatter"
)

DEFAULT_INPUT = (
    ROOT
    / "outputs"
    / "writer"
    / "paper.md"
)

DEFAULT_OUTPUT_DIR = (
    ROOT
    / "outputs"
    / "formatter"
)

DEFAULT_OUTPUT = (
    DEFAULT_OUTPUT_DIR
    / "paper.tex"
)


# ============================================================
# 读取 Formatter Prompt
# ============================================================

def read_formatter_prompt() -> str:
    """
    读取 Formatter 总体 Prompt。
    """

    if not FORMATTER_PROMPT_PATH.is_file():

        raise FileNotFoundError(
            f"Formatter Prompt 不存在："
            f"{FORMATTER_PROMPT_PATH}"
        )

    return FORMATTER_PROMPT_PATH.read_text(
        encoding="utf-8"
    ).strip()


# ============================================================
# 获取 Formatter Skills
# ============================================================

def get_formatter_skills() -> list[Path]:
    """
    自动扫描 skills/formatter 下所有 .md 文件。
    """

    if not FORMATTER_SKILL_DIR.is_dir():

        raise FileNotFoundError(
            f"Formatter Skill 目录不存在："
            f"{FORMATTER_SKILL_DIR}"
        )

    skill_files = sorted(
        FORMATTER_SKILL_DIR.glob("*.md")
    )

    if not skill_files:

        raise RuntimeError(
            f"Formatter Skill 目录中没有任何 .md 文件："
            f"{FORMATTER_SKILL_DIR}"
        )

    return skill_files


# ============================================================
# 读取全部 Formatter Skills
# ============================================================

def read_formatter_skills() -> str:
    """
    将全部 Formatter Skills 拼接成排版规则上下文。
    """

    parts = []

    for skill_path in get_formatter_skills():

        content = skill_path.read_text(
            encoding="utf-8"
        ).strip()

        parts.append(
            f"""
========================================
FORMATTER SKILL：{skill_path.name}
========================================

{content}
""".strip()
        )

    return "\n\n".join(
        parts
    )


# ============================================================
# 创建 Formatter Agent
# ============================================================

def create_formatter_agent() -> Agent:
    """
    创建 Formatter Agent。
    """

    formatter_prompt = (
        read_formatter_prompt()
    )

    formatter_skills = (
        read_formatter_skills()
    )

    instructions = f"""
========================================
Formatter 总体职责
========================================

{formatter_prompt}


========================================
Formatter 排版 Skills
========================================

{formatter_skills}
""".strip()

    return Agent(
        name="CUMCM Formatter",

        instructions=instructions,

        model=get_model(
            "deepseek"
        ),
    )


# ============================================================
# 构造 Formatter 任务
# ============================================================

def build_formatter_task(
    markdown_text: str,
    input_path: Path,
) -> str:
    """
    构造 Markdown -> LaTeX 转换任务。
    """

    return f"""
请将下面这篇已经经过人工审核确认的数学建模 Markdown 论文，
转换为完整、规范、可直接使用 XeLaTeX 编译的 LaTeX 文档。


========================================
输入文件
========================================

{input_path.as_posix()}


========================================
转换要求
========================================

1. 严格遵守 Formatter Prompt 和全部 Formatter Skills。

2. 当前任务仅负责论文排版转换，不重新建模。

3. 不得修改：
   - 数学模型；
   - 建模方法；
   - 数学公式含义；
   - 数值结果；
   - 表格数据；
   - 最终结论；
   - 参考文献实质内容；
   - 附录程序逻辑。

4. 可以为了 LaTeX 正常排版进行：
   - 标题层级转换；
   - 数学环境调整；
   - 特殊字符转义；
   - 表格环境调整；
   - 图片环境调整；
   - 图题和表题排版；
   - 代码环境调整；
   - 字体字号设置；
   - 页面格式设置；
   - 合理分页；
   - 必要的 LaTeX 语法修复。

5. Markdown 中已经实际插入的图片，
   必须转换为真正的 LaTeX figure 环境。

6. Markdown 中已有表格，
   必须转换成适合论文排版的 LaTeX 表格。

7. Markdown 中已有公式必须保持数学意义完全不变。

8. 中文文档以 XeLaTeX 为目标编译器。

9. 最终必须生成完整独立 LaTeX 文档。

10. LaTeX 正文必须包含：

\\documentclass

\\begin{{document}}

\\end{{document}}

11. 不要输出：
   - Markdown 代码块；
   - ```latex；
   - ```tex；
   - 转换说明；
   - 修改说明；
   - 思考过程；
   - 与最终 LaTeX 无关的额外文字。


========================================
Markdown 论文开始
========================================

{markdown_text}

========================================
Markdown 论文结束
========================================
""".strip()


# ============================================================
# 从模型输出中提取完整 LaTeX
# ============================================================

def extract_latex_document(
    text: str
) -> str:
    """
    从模型原始输出中提取：

    \\documentclass
    ...
    \\end{document}

    即使模型前后输出了解释、Markdown fence 等内容，
    也只保留真正的 LaTeX 文档。
    """

    if not text:

        raise RuntimeError(
            "Formatter 没有返回任何内容。"
        )

    text = text.strip()

    start_marker = (
        "\\documentclass"
    )

    end_marker = (
        "\\end{document}"
    )

    start = text.find(
        start_marker
    )

    if start == -1:

        raise RuntimeError(
            "Formatter 输出中没有找到 "
            "\\documentclass。"
        )

    end = text.rfind(
        end_marker
    )

    if end == -1:

        raise RuntimeError(
            "Formatter 输出中没有找到 "
            "\\end{document}。"
        )

    if end < start:

        raise RuntimeError(
            "Formatter 输出中的 LaTeX "
            "文档结构顺序异常。"
        )

    end += len(
        end_marker
    )

    latex_text = (
        text[start:end]
        .strip()
    )

    return latex_text


# ============================================================
# LaTeX 基础校验
# ============================================================

def validate_latex_output(
    latex_text: str
) -> None:
    """
    对模型输出进行基础结构校验。
    """

    if not latex_text:

        raise RuntimeError(
            "LaTeX 输出为空。"
        )

    stripped = (
        latex_text
        .lstrip()
    )

    if not stripped.startswith(
        "\\documentclass"
    ):

        raise RuntimeError(
            "Formatter 输出无效："
            "LaTeX 文档没有以 "
            "\\documentclass 开头。"
        )

    if "\\begin{document}" not in latex_text:

        raise RuntimeError(
            "Formatter 输出无效："
            "未找到 "
            "\\begin{document}。"
        )

    if "\\end{document}" not in latex_text:

        raise RuntimeError(
            "Formatter 输出无效："
            "未找到 "
            "\\end{document}。"
        )

    begin_pos = latex_text.find(
        "\\begin{document}"
    )

    end_pos = latex_text.rfind(
        "\\end{document}"
    )

    if begin_pos >= end_pos:

        raise RuntimeError(
            "Formatter 输出无效："
            "document 环境顺序错误。"
        )


# ============================================================
# Formatter 主函数
# ============================================================

def format_markdown_to_latex(
    input_path: Path | str,
    output_path: Path | str | None = None,
) -> Path:
    """
    将审核完成的 Markdown 论文转换为 LaTeX。
    """

    # --------------------------------------------------------
    # 输入路径
    # --------------------------------------------------------

    input_path = Path(
        input_path
    )

    if not input_path.is_absolute():

        input_path = (
            ROOT
            / input_path
        )

    input_path = (
        input_path
        .resolve()
    )

    if not input_path.is_file():

        raise FileNotFoundError(
            f"Formatter 输入文件不存在："
            f"{input_path}"
        )


    # --------------------------------------------------------
    # 输出路径
    # --------------------------------------------------------

    if output_path is None:

        output_path = (
            DEFAULT_OUTPUT
        )

    else:

        output_path = Path(
            output_path
        )

        if not output_path.is_absolute():

            output_path = (
                ROOT
                / output_path
            )

    output_path = (
        output_path
        .resolve()
    )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )


    # --------------------------------------------------------
    # 读取 Markdown
    # --------------------------------------------------------

    markdown_text = (
        input_path
        .read_text(
            encoding="utf-8-sig"
        )
    )

    if not markdown_text.strip():

        raise RuntimeError(
            f"Formatter 输入 Markdown 为空："
            f"{input_path}"
        )


    # --------------------------------------------------------
    # 创建 Agent
    # --------------------------------------------------------

    agent = (
        create_formatter_agent()
    )


    # --------------------------------------------------------
    # 构造任务
    # --------------------------------------------------------

    task = build_formatter_task(
        markdown_text=markdown_text,
        input_path=input_path,
    )


    # --------------------------------------------------------
    # 显示任务信息
    # --------------------------------------------------------

    print()
    print(
        "========================================"
    )

    print(
        "运行 Formatter"
    )

    print(
        "========================================"
    )

    print(
        f"输入 Markdown："
        f"{input_path}"
    )

    print(
        f"输出 LaTeX："
        f"{output_path}"
    )

    print()

    print(
        "正在调用 Formatter Agent..."
    )


    # --------------------------------------------------------
    # 调用 Agent
    # --------------------------------------------------------

    result = Runner.run_sync(
        agent,
        task
    )

    raw_output = (
        result.final_output
    )


    # --------------------------------------------------------
    # 输出部分原始结果用于调试
    # --------------------------------------------------------

    print()
    print(
        "========== Formatter 原始输出开头 =========="
    )

    if raw_output:

        print(
            raw_output[:1000]
        )

    else:

        print(
            "[空输出]"
        )

    print(
        "============================================"
    )


    # --------------------------------------------------------
    # 提取真正的 LaTeX 文档
    # --------------------------------------------------------

    latex_text = (
        extract_latex_document(
            raw_output
        )
    )


    # --------------------------------------------------------
    # 基础校验
    # --------------------------------------------------------

    validate_latex_output(
        latex_text
    )


    # --------------------------------------------------------
    # 保存 paper.tex
    # --------------------------------------------------------

    output_path.write_text(
        latex_text + "\n",
        encoding="utf-8"
    )


    # --------------------------------------------------------
    # 完成
    # --------------------------------------------------------

    print()
    print(
        "========================================"
    )

    print(
        "Formatter 转换完成"
    )

    print(
        "========================================"
    )

    print(
        f"LaTeX 文件："
        f"{output_path}"
    )

    return output_path


# ============================================================
# 独立运行入口
# ============================================================

if __name__ == "__main__":

    format_markdown_to_latex(
        input_path=DEFAULT_INPUT,
        output_path=DEFAULT_OUTPUT,
    )