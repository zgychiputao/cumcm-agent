import sys
from pathlib import Path
import json
from dotenv import load_dotenv

# Keep Unicode model output printable on Windows.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


# =========================
# 添加项目根目录到Python路径
# =========================

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT)
)


# =========================
# 项目模块
# =========================

load_dotenv(ROOT / ".env")

from app_agents.analyst import run_analyst
from app_agents.modeler import run_modeler
from app_agents.designer import run_designer

from app_agents.writer import run_writer

from schemas.modeler_input import ModelerInput
from schemas.plan import Plan

from tools.codex_runner import run_codex


# =========================
# 输出目录
# =========================

OUTPUT_DIR = ROOT / "outputs"

OUTPUT_DIR.mkdir(
    exist_ok=True
)



# =========================
# JSON保存工具
# =========================

def save_json(
    data,
    path
):

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            data,
            f,
            ensure_ascii=False,
            indent=2
        )



# =========================
# Analyst -> Modeler转换
# =========================

def build_modeler_input(
    subproblem
):

    return ModelerInput(
        subproblem=subproblem
    )



# =========================
# 自动发现题目文件
# =========================

def find_problem_file() -> Path:

    problem_dir = ROOT / "problems"

    supported_suffixes = {
        ".pdf",
        ".txt",
        ".md",
        ".docx",
    }

    if not problem_dir.is_dir():
        raise FileNotFoundError(
            f"problems目录不存在：{problem_dir}"
        )

    for file in problem_dir.iterdir():

        if (
            file.is_file()
            and file.suffix.lower()
            in supported_suffixes
        ):
            return file.resolve()

    raise FileNotFoundError(
        f"problems目录中没有找到题目文件：{problem_dir}"
    )


# =========================
# 主流程
# =========================

def run_pipeline(
    problem_file
):


    print("=" * 30)
    print("读取题目")
    print("=" * 30)



    problem_path = Path(problem_file)
    if not problem_path.is_absolute():
        problem_path = ROOT / problem_path
    problem_path = problem_path.resolve()
    if not problem_path.is_file():
        raise FileNotFoundError(f"Problem file does not exist: {problem_path}")




    # =====================
    # Analyst阶段
    # =====================

    print("=" * 30)
    print("运行 Analyst")
    print("=" * 30)


    analysis = run_analyst(
        problem_path
    )


    print(
        "Analyst完成"
    )


    save_json(
        analysis.model_dump(),

        OUTPUT_DIR /
        "problem_analysis.json"
    )



    # =====================
    # Modeler阶段
    # =====================
    final_plan_files = []
    final_plans = []

    



    # =====================
    # Codex阶段
    # =====================


    print("=" * 30)
    print("运行 Codex")
    print("=" * 30)



    for subproblem in analysis.subproblems:

        print("=" * 30)
        print(f"运行 Modeler:{subproblem.id}")
        print("=" * 30)


        modeler_input = build_modeler_input(
            subproblem
        )


        plan = run_modeler(
            modeler_input
        )


        save_json(
            plan.model_dump(),
            OUTPUT_DIR /
            f"{plan.subproblem_id}_subproblem_plan.json"
        )

        

        workspace = (
            ROOT
            /
            "workplaces"
            /
            plan.subproblem_id
        )


        workspace.mkdir(
            parents=True,
            exist_ok=True
        )


        # =====================
        # 清理上一轮运行状态
        # =====================

        old_plan_file = workspace / "plan.json"
        old_result_file = workspace / "result.json"
        stale_final_plan_file = OUTPUT_DIR / f"{plan.subproblem_id}_final_plan.json"

        if old_plan_file.exists():
            old_plan_file.unlink()

        if old_result_file.exists():
            old_result_file.unlink()

        # Prevent a failed run from exposing an older final plan as current.
        if stale_final_plan_file.exists():
            stale_final_plan_file.unlink()


        task_file = (
            workspace
            /
            "task.json"
        )


        


        save_json(
            plan.model_dump(),
            task_file
        )


        print(
            f"Codex执行:{plan.subproblem_id}"
        )


        result = run_codex(
            workspace
        )


        print(result)


        result_file = workspace / "result.json"

        if not result_file.is_file():
            raise RuntimeError(
                f"Codex did not create required file: {result_file}"
            )

        try:
            check_result = json.loads(
                result_file.read_text(
                    encoding="utf-8-sig"
                )
            )

        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Invalid JSON in {result_file}: {exc}"
            ) from exc
        # =====================
        # Designer阶段
        # =====================

        print("=" * 30)
        print(f"运行 Designer:{plan.subproblem_id}")
        print("=" * 30)

        designer_plan = run_designer(
            subproblem,
            plan,
            check_result
        )

        print(
            f"{plan.subproblem_id} Designer完成"
        )
            


        # =====================
        # 保存 Designer Plan 到工作区
        # =====================

        plan_file = (
            workspace
            /
            "plan.json"
        )

        save_json(
            designer_plan.model_dump(),
            plan_file
        )

        print(
            f"Plan已写入工作区:{plan_file}"
        )


        # =====================
        # 第二次 Codex
        # =====================

        print("=" * 30)
        print(
            f"Codex正式执行:{plan.subproblem_id}"
        )
        print("=" * 30)

        result = run_codex(
            workspace
        )

        print(result)


        # =====================
        # 读取 Coder 更新后的 Plan
        # =====================

        if not plan_file.is_file():
            raise RuntimeError(
                f"Codex did not preserve plan file: {plan_file}"
            )

        final_plan = Plan.model_validate_json(
            plan_file.read_text(
                encoding="utf-8-sig"
            )
        )


        # =====================
        # 检查最终状态
        # =====================

        if final_plan.status != "completed":
            raise RuntimeError(
                f"{final_plan.subproblem_id} "
                f"Plan未完成，status={final_plan.status}"
            )


        # =====================
        # 保存 Final Plan
        # =====================

        final_plan_file = (
            OUTPUT_DIR
            /
            f"{final_plan.subproblem_id}_final_plan.json"
        )

        save_json(
            final_plan.model_dump(),
            final_plan_file
        )

        final_plan_files.append(
            final_plan_file
        )

        # Writer 最终只读取已经完成的 Final Plan
        final_plans.append(
            final_plan.model_dump()
        )

        print(
            f"{final_plan.subproblem_id} Final Plan完成"
        )
        print("="*30)

    # =====================
    # Writer阶段
    # 所有 Final Plan 完成后统一写论文
    # =====================

    print("=" * 30)
    print("运行 Writer")
    print("=" * 30)

    if not final_plans:
        raise RuntimeError(
            "没有可供 Writer 使用的 Final Plan。"
        )

    writer_workspace = (
        OUTPUT_DIR
        /
        "writer"
    )

    # =====================
    # Writer读取题目正文
    # =====================

    if problem_path.suffix.lower() == ".pdf":

        import pymupdf

        doc = pymupdf.open(
            problem_path
        )

        try:

            problem_text = "\n".join(
                page.get_text("text")
                for page in doc
            )

        finally:

            doc.close()

    else:

        problem_text = problem_path.read_text(
            encoding="utf-8"
        )


    paper = run_writer(
        problem=problem_text,
        plans=final_plans,
        workspace=writer_workspace
    )

    paper_file = (
        writer_workspace
        /
        "paper.md"
    )

    if not paper_file.is_file():
        raise RuntimeError(
            f"Writer did not create paper file: {paper_file}"
        )

    print(
        f"Writer完成，论文已生成：{paper_file}"
    )


    print("=" * 30)
    print("Pipeline完成")
    print("=" * 30)
    




# =========================
# 入口
# =========================

if __name__ == "__main__":

    problem_file = find_problem_file()

    print(
        f"自动发现题目文件：{problem_file}"
    )

    run_pipeline(
        problem_file
    )
