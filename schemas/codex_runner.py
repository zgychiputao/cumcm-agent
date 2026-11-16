import subprocess
from pathlib import Path


def run_codex(workspace):

    workspace = Path(workspace)

    cmd = [
        "codex",

        "--sandbox",
        "workspace-write",

        "--ask-for-approval",
        "never",

        "-C",
        str(workspace),

        "-p",
        "coder"
    ]


    result = subprocess.run(
        cmd,
        cwd=workspace,
        text=True,
        capture_output=True
    )


    if result.returncode != 0:
        raise RuntimeError(
            result.stderr
        )


    return result.stdout
    
    FINAL_CODER_PROMPT = (
    Path(__file__).resolve()
    .parent.parent
    / "prompts"
    / "final_coder.txt"
)
    def run_final_codex(workspace: Path):

    workspace = Path(workspace)

    plan_file = workspace / "plan.json"

    if not plan_file.exists():
        raise FileNotFoundError(
            f"没有找到 Plan 文件: {plan_file}"
        )

    command = [
        "codex",
        "exec",

        "--approve-for-me",

        "--skip-git-repo-check",

        "--color",
        "never",

        "-C",
        str(workspace),

        FINAL_CODER_PROMPT.read_text(
            encoding="utf-8"
        )
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    if result.returncode != 0:

        details = (
            result.stderr
            or result.stdout
            or "Codex 未返回错误信息"
        )

        raise RuntimeError(
            f"Final Codex failed with "
            f"exit code {result.returncode} "
            f"in {workspace}:\n{details}"
        )

    return result.stdout