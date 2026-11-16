# parsers/problem_parser.py

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Any

from parsers.pdf_parser import (
    PDFParseResult,
    parse_pdf,
)


VisionDescriber = Callable[[Path, int], str]


@dataclass
class ProblemParseResult:
    source_file: str
    source_type: str
    problem_text: str
    visuals: list[dict[str, Any]]
    scanned_pages: list[int]

    def model_dump(self) -> dict[str, Any]:
        return {
            "source_file": self.source_file,
            "source_type": self.source_type,
            "problem_text": self.problem_text,
            "visuals": self.visuals,
            "scanned_pages": self.scanned_pages,
        }


def parse_problem(
    problem_file: str | Path,
    output_dir: str | Path,
    vision_describer: VisionDescriber | None = None,
) -> ProblemParseResult:
    """
    统一题目解析入口。

    当前支持：
    - .txt
    - .md
    - .pdf

    PDF 会额外提取页面图片信息。
    """

    problem_path = Path(problem_file).resolve()

    if not problem_path.is_file():
        raise FileNotFoundError(
            f"题目文件不存在：{problem_path}"
        )

    suffix = problem_path.suffix.lower()

    if suffix in {".txt", ".md"}:

        text = problem_path.read_text(
            encoding="utf-8",
        )

        return ProblemParseResult(
            source_file=str(problem_path),
            source_type=suffix.lstrip("."),
            problem_text=text,
            visuals=[],
            scanned_pages=[],
        )

    if suffix == ".pdf":

        pdf_result: PDFParseResult = parse_pdf(
            pdf_path=problem_path,
            output_dir=output_dir,
            vision_describer=vision_describer,
        )

        return ProblemParseResult(
            source_file=pdf_result.source_file,
            source_type="pdf",
            problem_text=pdf_result.text,
            visuals=[
                {
                    "page": item.page,
                    "kind": item.kind,
                    "path": item.path,
                    "description": item.description,
                }
                for item in pdf_result.visuals
            ],
            scanned_pages=pdf_result.scanned_pages,
        )

    raise ValueError(
        f"暂不支持的题目格式：{suffix}"
    )


def build_analyst_input(
    parsed_problem: ProblemParseResult,
) -> str:
    """
    将统一解析结果组织为 Analyst 的文本输入。

    如果视觉模型已经生成 description，
    Analyst 将同时得到题目图片中的有效信息。

    如果尚未接视觉模型，则保留图片路径与页码，
    不虚构图片内容。
    """

    parts = [
        "==============================",
        "题目正文",
        "==============================",
        parsed_problem.problem_text.strip(),
    ]

    described_visuals = [
        item
        for item in parsed_problem.visuals
        if item.get("description")
    ]

    if described_visuals:

        parts.extend(
            [
                "",
                "==============================",
                "题目图片 / 图形信息",
                "==============================",
            ]
        )

        for index, item in enumerate(
            described_visuals,
            start=1,
        ):
            parts.append(
                f"\n图形 {index}"
                f"\n页码：{item['page']}"
                f"\n类型：{item['kind']}"
                f"\n信息：{item['description']}"
            )

    if parsed_problem.scanned_pages:

        parts.extend(
            [
                "",
                "==============================",
                "解析提醒",
                "==============================",
                (
                    "以下页面正文文本较少，可能是扫描页或以图片为主："
                    + ", ".join(
                        str(page)
                        for page in parsed_problem.scanned_pages
                    )
                ),
            ]
        )

    return "\n".join(parts)


def save_problem_parse_result(
    parsed_problem: ProblemParseResult,
    output_file: str | Path,
) -> None:

    output_file = Path(output_file)
    output_file.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_file.write_text(
        json.dumps(
            parsed_problem.model_dump(),
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
