import json
from pathlib import Path

from agents import function_tool
from docx import Document


def read_plain_text(path: Path) -> str:
    """
    读取 UTF-8 纯文本文件。
    """

    return path.read_text(
        encoding="utf-8"
    )


def read_json_file(path: Path) -> str:
    """
    读取 JSON 文件，并格式化为字符串。
    """

    with path.open(
        "r",
        encoding="utf-8"
    ) as file:
        data = json.load(file)

    return json.dumps(
        data,
        ensure_ascii=False,
        indent=2
    )


def read_docx_file(path: Path) -> str:
    """
    读取 DOCX 文件中的段落文本。
    """

    document = Document(path)

    paragraphs = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    return "\n".join(paragraphs)


@function_tool
def read_file(file_path: str) -> str:
    """
    读取本地文件内容。

    当前支持：
    - .txt
    - .md
    - .json
    - .docx

    根据文件扩展名自动选择正确的解析方式。
    """

    path = Path(file_path)

    if not path.exists():
        return f"文件不存在: {file_path}"

    if not path.is_file():
        return f"指定路径不是文件: {file_path}"

    suffix = path.suffix.lower()

    if suffix in [".txt", ".md"]:
        return read_plain_text(path)

    if suffix == ".json":
        return read_json_file(path)

    if suffix == ".docx":
        return read_docx_file(path)

    return f"暂不支持的文件格式: {suffix}"
    