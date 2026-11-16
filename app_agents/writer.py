# app_agents/writer.py

import json
import re
from pathlib import Path

from agents import Agent, Runner

from providers.factory import get_model
from parsers.json_parser import extract_json_object


# ============================================================
# 项目路径
# ============================================================

ROOT = Path(__file__).resolve().parent.parent

WRITER_SKILL_DIR = (
    ROOT
    / "skills"
    / "writer"
)

DEFAULT_WRITER_WORKSPACE = (
    ROOT
    / "outputs"
    / "writer"
)


# ============================================================
# 获取当前实际存在的 Writer Skills
# ============================================================

def get_available_skills() -> list[str]:
    """
    自动扫描 skills/writer 目录中实际存在的 .md 文件。

    structure.md 只负责生成论文结构，
    不作为正文部分的写作 Skill。
    """

    if not WRITER_SKILL_DIR.exists():
        raise FileNotFoundError(
            f"Writer Skill 目录不存在：{WRITER_SKILL_DIR}"
        )

    skills = []

    for path in WRITER_SKILL_DIR.glob("*.md"):

        if path.name == "structure.md":
            continue

        skills.append(
            path.name
        )

    skills.sort()

    if not skills:
        raise RuntimeError(
            f"Writer Skill 目录中没有可用的专项 Skill："
            f"{WRITER_SKILL_DIR}"
        )

    return skills


# ============================================================
# 读取 Skill
# ============================================================

def read_skill(
    skill_name: str
) -> str:
    """
    读取指定 Writer Skill。
    """

    if not skill_name.endswith(".md"):
        skill_name += ".md"

    skill_path = (
        WRITER_SKILL_DIR
        / skill_name
    )

    if not skill_path.exists():

        raise FileNotFoundError(
            "\n"
            f"Writer Skill 不存在：{skill_path}\n"
            f"当前实际可用 Skill：{get_available_skills()}"
        )

    return skill_path.read_text(
        encoding="utf-8"
    )


# ============================================================
# Final Plans 格式化
# ============================================================

def format_plans(
    plans: list[dict]
) -> str:
    """
    将所有 Final Plan 转换为 Writer 可读取的文本。
    """

    if not plans:
        raise ValueError(
            "Writer 没有收到任何 Final Plan。"
        )

    parts = []

    for index, plan in enumerate(
        plans,
        start=1
    ):

        plan_text = json.dumps(
            plan,
            ensure_ascii=False,
            indent=2
        )

        parts.append(
            f"""
==============================
Final Plan {index}
==============================

{plan_text}
"""
        )

    return "\n".join(parts)


# ============================================================
# 创建 Writer Agent
# ============================================================

def create_writer_agent(
    skill_content: str
) -> Agent:
    """
    每一次写作调用只加载当前需要的 Skill。
    """

    return Agent(
        name="Writer",

        instructions=skill_content,

        model=get_model(
            "deepseek"
        ),
    )


# ============================================================
# Structure 任务构造
# ============================================================

def build_structure_task(
    problem: str,
    plans: list[dict]
) -> str:
    """
    structure.md 只负责确定：
    1. 论文有哪些部分
    2. 各部分顺序
    3. 各部分使用哪个现有 Skill
    """

    plans_text = format_plans(
        plans
    )

    available_skills = (
        get_available_skills()
    )

    available_skills_text = "\n".join(
        f"- {skill}"
        for skill in available_skills
    )

    return f"""
你现在只负责规划这篇数学建模论文的整体结构。

请依据：

1. 原始题目；
2. 所有已经完成的 Final Plan；
3. 当前加载的 structure Skill；

确定这篇论文应该由哪些部分组成，
以及每个部分应该由哪个专项 Writer Skill 负责。


==============================
原始题目
==============================

{problem}


==============================
Final Plans
==============================

{plans_text}


==============================
当前实际存在的专项 Writer Skills
==============================

{available_skills_text}


只能从上面的 Skill 文件中选择。

同一个 Skill 可以负责多个论文部分。

如果某一个论文部分没有完全对应的专项 Skill，
应从现有 Skill 中选择职责最接近的 Skill。

禁止创建任何不存在的 Skill 文件名。


最终只返回一个 JSON 对象：

{{
  "sections": [
    {{
      "name": "论文部分名称",
      "skill": "实际存在的skill文件名"
    }}
  ]
}}


要求：

1. sections 的顺序就是最终论文的拼接顺序；
2. name 表示该论文部分的名称；
3. skill 必须严格来自上面的实际 Skill 列表；
4. 可以重复使用同一个 Skill；
5. 当前只进行论文结构规划；
6. 不撰写任何论文正文；
7. 不输出解释；
8. 不输出 Markdown 代码块；
9. 最终只返回 JSON。
"""


# ============================================================
# 生成论文 Structure
# ============================================================

def generate_structure(
    problem: str,
    plans: list[dict]
) -> list[dict]:

    structure_skill = read_skill(
        "structure.md"
    )

    agent = create_writer_agent(
        structure_skill
    )

    task = build_structure_task(
        problem,
        plans
    )

    result = Runner.run_sync(
        agent,
        task
    )

    raw_output = (
        result.final_output
    )

    print()
    print(
        "========== Writer Structure 原始输出 =========="
    )
    print(raw_output)

    # 使用项目已有 JSON Parser
    json_text = extract_json_object(
        raw_output
    )

    structure = json.loads(
        json_text
    )

    sections = structure.get(
        "sections"
    )

    if not isinstance(
        sections,
        list
    ):

        raise RuntimeError(
            "Structure 输出缺少合法的 sections 数组。"
        )

    if not sections:

        raise RuntimeError(
            "Structure 没有生成任何论文部分。"
        )


    # ========================================================
    # 程序级校验
    # 防止 Structure 生成不存在的 Skill
    # ========================================================

    available_skills = set(
        get_available_skills()
    )

    for index, section in enumerate(
        sections,
        start=1
    ):

        if not isinstance(
            section,
            dict
        ):
            raise RuntimeError(
                f"Structure 第 {index} 个 section "
                f"不是合法对象。"
            )

        section_name = section.get(
            "name"
        )

        skill_name = section.get(
            "skill"
        )

        if not section_name:
            raise RuntimeError(
                f"Structure 第 {index} 个 section "
                f"缺少 name。"
            )

        if not skill_name:
            raise RuntimeError(
                f"Structure 中的 "
                f"“{section_name}”缺少 skill。"
            )

        if skill_name not in available_skills:

            raise RuntimeError(
                "\n"
                f"Structure 为“{section_name}”"
                f"生成了不存在的 Skill："
                f"{skill_name}\n"
                f"当前实际可用 Skill："
                f"{sorted(available_skills)}"
            )

    return sections


# ============================================================
# 构造单个论文部分的写作任务
# ============================================================

def build_section_task(
    section_name: str,
    problem: str,
    plans: list[dict]
) -> str:
    """
    当前调用只负责一个论文部分。

    具体怎么写由当前加载的 Skill 决定。
    """

    plans_text = format_plans(
        plans
    )

    return f"""
你现在只负责完成数学建模论文中的这一部分：

【{section_name}】

具体写作方式、内容重点和表达要求，
全部按照当前加载的 Writer Skill 执行。


==============================
原始题目
==============================

{problem}


==============================
Final Plans
==============================

{plans_text}


==============================
当前需要生成的论文部分
==============================

{section_name}


请完成当前部分。

要求：

1. 只生成当前论文部分；
2. 不生成其他论文部分；
3. 不重新设计模型；
4. 不改变 Final Plan 中已经确定的方法；
5. 不修改 Final Plan 中已有计算结果；
6. 不虚构不存在的数据或计算结果；
7. 不输出思考过程；
8. 不解释你的工作过程；
9. 输出内容必须能够直接作为 Markdown 论文的一部分参与最终拼接。
"""


# ============================================================
# 生成单个论文部分
# ============================================================

def generate_section(
    section_name: str,
    skill_name: str,
    problem: str,
    plans: list[dict]
) -> str:

    # --------------------------------------------------------
    # 只读取当前部分对应 Skill
    # --------------------------------------------------------

    skill_content = read_skill(
        skill_name
    )

    # --------------------------------------------------------
    # 每个部分独立创建 Writer Agent
    # --------------------------------------------------------

    agent = create_writer_agent(
        skill_content
    )

    task = build_section_task(
        section_name=section_name,
        problem=problem,
        plans=plans
    )

    print()
    print(
        f"========== 开始生成：{section_name} =========="
    )
    print(
        f"使用 Skill：{skill_name}"
    )

    result = Runner.run_sync(
        agent,
        task
    )

    content = (
        result.final_output
        .strip()
    )

    if not content:
        raise RuntimeError(
            f"Writer 没有生成：{section_name}"
        )

    print(
        f"========== {section_name} 生成完成 =========="
    )

    return content


# ============================================================
# 安全文件名
# ============================================================

def safe_filename(
    name: str
) -> str:

    name = re.sub(
        r'[\\/:*?"<>|]',
        "_",
        name
    )

    name = name.strip()

    if not name:
        return "section"

    return name


# ============================================================
# 拼接所有论文部分
# ============================================================

def assemble_sections(
    generated_sections: list[dict]
) -> str:
    """
    不再调用 LLM。

    只按照 Structure 顺序，
    将已经生成的各部分原样拼接。
    """

    if not generated_sections:
        raise RuntimeError(
            "没有可拼接的论文内容。"
        )

    contents = []

    for section in generated_sections:

        content = section[
            "content"
        ].strip()

        if content:
            contents.append(
                content
            )

    return (
        "\n\n".join(
            contents
        )
        + "\n"
    )


# ============================================================
# Writer 主流程
# ============================================================

def run_writer(
    problem: str,
    plans: list[dict],
    workspace: Path | str | None = None
) -> str:
    """
    Writer 完整工作流：

    1. 读取 structure.md
    2. 生成论文结构
    3. 自动扫描真实可用 Writer Skills
    4. 按 Structure 顺序逐部分生成
    5. 每部分只读取对应 Skill
    6. 每部分分别保存
    7. 最终按照顺序拼接
    8. 输出 paper.md
    """


    # ========================================================
    # Writer 工作目录
    # ========================================================

    if workspace is None:

        workspace = (
            DEFAULT_WRITER_WORKSPACE
        )

    else:

        workspace = Path(
            workspace
        )

    workspace.mkdir(
        parents=True,
        exist_ok=True
    )


    # ========================================================
    # 显示当前 Skill
    # ========================================================

    print()
    print(
        "========== 当前 Writer Skills =========="
    )

    available_skills = (
        get_available_skills()
    )

    for skill in available_skills:
        print(
            f"- {skill}"
        )


    # ========================================================
    # 第一阶段：生成论文 Structure
    # ========================================================

    sections = generate_structure(
        problem=problem,
        plans=plans
    )


    # ========================================================
    # 保存 Structure
    # ========================================================

    structure_file = (
        workspace
        / "structure.json"
    )

    structure_file.write_text(
        json.dumps(
            {
                "sections": sections
            },
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


    print()
    print(
        "========== 论文结构 =========="
    )

    for index, section in enumerate(
        sections,
        start=1
    ):

        print(
            f"{index}. "
            f"{section['name']} "
            f"-> "
            f"{section['skill']}"
        )


    # ========================================================
    # 第二阶段：逐部分生成
    # ========================================================

    generated_sections = []


    for index, section in enumerate(
        sections,
        start=1
    ):

        section_name = section[
            "name"
        ]

        skill_name = section[
            "skill"
        ]


        # ----------------------------------------------------
        # 当前部分单独调用 Writer
        # ----------------------------------------------------

        content = generate_section(
            section_name=section_name,
            skill_name=skill_name,
            problem=problem,
            plans=plans
        )


        generated_sections.append(
            {
                "index": index,
                "name": section_name,
                "skill": skill_name,
                "content": content
            }
        )


        # ----------------------------------------------------
        # 动态保存当前部分
        # 只是中间产物，不是固定输出接口
        # ----------------------------------------------------

        filename = (
            f"{index:02d}_"
            f"{safe_filename(section_name)}"
            ".md"
        )

        section_file = (
            workspace
            / filename
        )

        section_file.write_text(
            content + "\n",
            encoding="utf-8"
        )


    # ========================================================
    # 第三阶段：拼接论文
    # ========================================================

    paper = assemble_sections(
        generated_sections
    )


    # ========================================================
    # 保存最终 Markdown
    # ========================================================

    paper_file = (
        workspace
        / "paper.md"
    )

    paper_file.write_text(
        paper,
        encoding="utf-8"
    )


    # ========================================================
    # 保存生成记录
    # ========================================================

    generation_record = []

    for section in generated_sections:

        generation_record.append(
            {
                "index": section[
                    "index"
                ],
                "name": section[
                    "name"
                ],
                "skill": section[
                    "skill"
                ]
            }
        )


    record_file = (
        workspace
        / "generation_record.json"
    )

    record_file.write_text(
        json.dumps(
            {
                "sections": generation_record
            },
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )


    # ========================================================
    # 完成
    # ========================================================

    print()
    print(
        "========================================"
    )

    print(
        "Writer 全部写作任务完成"
    )

    print(
        f"Structure：{structure_file}"
    )

    print(
        f"最终论文：{paper_file}"
    )

    print(
        "========================================"
    )


    return paper