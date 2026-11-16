"""Run the Coder stage with Codex in non-interactive mode."""

import subprocess
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent

CODER_PROMPT = (
    ROOT
    / "prompts"
    / "coder.txt"
)


def find_codex_exe() -> Path:
    releases_dir = (
        Path.home()
        / ".codex"
        / "packages"
        / "standalone"
        / "releases"
    )

    if not releases_dir.is_dir():
        raise RuntimeError(
            f"Codex releases directory does not exist: {releases_dir}"
        )

    candidates = []

    for release_dir in releases_dir.iterdir():
        if not release_dir.is_dir():
            continue

        codex_exe = release_dir / "bin" / "codex.exe"

        if codex_exe.is_file():
            candidates.append(codex_exe)

    if not candidates:
        raise RuntimeError(
            f"No usable Codex executable was found in: {releases_dir}"
        )

    candidates.sort(
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )

    return candidates[0]


def run_codex(
    workspace,
    timeout=1800,
    max_retries=3,
    retry_delay=5,
):

    workspace = Path(
        workspace
    ).resolve()

    task_file = (
        workspace
        / "task.json"
    )

    if not task_file.is_file():

        raise FileNotFoundError(
            f"Task file does not exist: "
            f"{task_file}"
        )

    if not CODER_PROMPT.is_file():

        raise FileNotFoundError(
            f"Coder prompt does not exist: "
            f"{CODER_PROMPT}"
        )

    codex_exe = find_codex_exe()

    print(
        f"使用 Codex：{codex_exe}"
    )


    command = [
        str(codex_exe),
        "exec",

        "--approve-for-me",

        "--skip-git-repo-check",

        "--color",
        "never",

        "-C",
        str(workspace),

        CODER_PROMPT.read_text(
            encoding="utf-8"
        ),
    ]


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
            f"Codex执行："
            f"{attempt}/{max_retries}"
        )

        print(
            "========================================"
        )

        try:

            result = subprocess.run(
                command,
                cwd=workspace,
                text=True,
                encoding="utf-8",
                errors="replace",
                capture_output=True,
                timeout=timeout,
                check=False,
            )

        except subprocess.TimeoutExpired as exc:

            last_error = (
                f"Codex timed out after "
                f"{timeout} seconds "
                f"in {workspace}"
            )

            print(
                "\n"
                "Codex执行超时"
            )

            print(
                last_error
            )

            if attempt >= max_retries:

                raise RuntimeError(
                    last_error
                ) from exc

            print(
                f"\n{retry_delay} 秒后重新执行 Codex..."
            )

            time.sleep(
                retry_delay
            )

            continue


        # =========================
        # 执行成功
        # =========================

        if result.returncode == 0:

            print(
                "\n"
                "Codex执行成功"
            )

            return (
                result.stdout
                .strip()
            )


        # =========================
        # 执行失败
        # =========================

        stdout = (
            result.stdout
            or ""
        ).strip()

        stderr = (
            result.stderr
            or ""
        ).strip()

        details = "\n".join(
            part
            for part in [
                stderr,
                stdout,
            ]
            if part
        )

        if not details:

            details = (
                "Codex returned no error details."
            )

        last_error = (
            f"Codex failed with exit code "
            f"{result.returncode} "
            f"in {workspace}:\n"
            f"{details}"
        )

        print(
            "\n"
            "========== Codex执行失败 =========="
        )

        print(
            last_error
        )


        # =========================
        # 已达到最大重试次数
        # =========================

        if attempt >= max_retries:

            break


        # =========================
        # 等待后重试
        # =========================

        print(
            f"\n{retry_delay} 秒后重新执行 Codex..."
        )

        time.sleep(
            retry_delay
        )


    # =========================
    # 连续失败
    # =========================

    raise RuntimeError(
        f"Codex连续 "
        f"{max_retries} 次执行失败。\n"
        f"最后一次错误：\n"
        f"{last_error}"
    )