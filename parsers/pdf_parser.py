from __future__ import annotations

from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

import pymupdf


@dataclass
class PDFVisualItem:
    page: int
    kind: str
    path: str


@dataclass
class PDFParseResult:
    source_file: str
    text: str
    page_texts: list[dict[str, Any]]
    visuals: list[PDFVisualItem]
    scanned_pages: list[int]

    def model_dump(self) -> dict[str, Any]:
        return {
            "source_file": self.source_file,
            "text": self.text,
            "page_texts": self.page_texts,
            "visuals": [
                asdict(item)
                for item in self.visuals
            ],
            "scanned_pages": self.scanned_pages,
        }


def _safe_name(name: str) -> str:
    bad_chars = '<>:"/\\|?*'

    for ch in bad_chars:
        name = name.replace(
            ch,
            "_"
        )

    return (
        name.strip()
        or "problem"
    )


def _page_has_visual_content(
    page: pymupdf.Page
) -> bool:

    # =========================
    # 检查页面是否包含位图
    # =========================

    try:
        images = page.get_images(
            full=True
        )

        if images:
            return True

    except Exception:
        pass


    # =========================
    # 检查页面是否包含矢量图形
    # =========================

    try:
        drawings = page.get_drawings()

        if drawings:
            return True

    except Exception:
        pass


    return False


def _render_page(
    page: pymupdf.Page,
    output_path: Path,
    dpi: int = 180,
):

    zoom = dpi / 72

    matrix = pymupdf.Matrix(
        zoom,
        zoom
    )

    pix = page.get_pixmap(
        matrix=matrix,
        alpha=False
    )

    pix.save(
        str(output_path)
    )


def parse_pdf(
    pdf_path: str | Path,
    output_dir: str | Path,
    render_dpi: int = 180,
    render_all_pages: bool = False,
) -> PDFParseResult:

    # =========================
    # 检查 PDF 文件
    # =========================

    pdf_path = Path(
        pdf_path
    ).resolve()

    if not pdf_path.is_file():
        raise FileNotFoundError(
            f"PDF文件不存在：{pdf_path}"
        )


    # =========================
    # 创建输出目录
    # =========================

    output_dir = Path(
        output_dir
    ).resolve()

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )


    stem = _safe_name(
        pdf_path.stem
    )


    render_dir = (
        output_dir
        /
        f"{stem}_pages"
    )

    image_dir = (
        output_dir
        /
        f"{stem}_images"
    )


    render_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    image_dir.mkdir(
        parents=True,
        exist_ok=True
    )


    # =========================
    # 打开 PDF
    # =========================

    doc = pymupdf.open(
        pdf_path
    )


    page_texts = []

    visuals = []

    scanned_pages = []

    full_text_parts = []


    try:

        # =========================
        # 逐页读取 PDF
        # =========================

        for page_index in range(
            len(doc)
        ):

            page_number = (
                page_index + 1
            )

            page = doc[
                page_index
            ]


            # =========================
            # 提取页面文字
            # =========================

            page_text = (
                page
                .get_text("text")
                .strip()
            )


            page_texts.append(
                {
                    "page":
                        page_number,

                    "text":
                        page_text,
                }
            )


            if page_text:

                full_text_parts.append(
                    f"\n"
                    f"===== PDF 第 {page_number} 页 ====="
                    f"\n"
                    f"{page_text}"
                    f"\n"
                )


            # =========================
            # 标记疑似扫描页
            # =========================

            if len(page_text) < 30:

                scanned_pages.append(
                    page_number
                )


            # =========================
            # 提取 PDF 内嵌图片
            # =========================

            seen_xrefs = set()


            for (
                image_index,
                image_info
            ) in enumerate(
                page.get_images(
                    full=True
                ),
                start=1
            ):

                xref = image_info[0]


                if xref in seen_xrefs:
                    continue


                seen_xrefs.add(
                    xref
                )


                try:

                    image_data = (
                        doc.extract_image(
                            xref
                        )
                    )

                except Exception:

                    continue


                extension = (
                    image_data
                    .get(
                        "ext",
                        "png"
                    )
                )


                image_path = (
                    image_dir
                    /
                    (
                        f"page_"
                        f"{page_number:03d}"
                        f"_image_"
                        f"{image_index:02d}"
                        f".{extension}"
                    )
                )


                image_path.write_bytes(
                    image_data[
                        "image"
                    ]
                )


                visuals.append(
                    PDFVisualItem(
                        page=
                            page_number,

                        kind=
                            "embedded_image",

                        path=
                            str(
                                image_path
                            ),
                    )
                )


            # =========================
            # 判断是否需要渲染整页
            # =========================

            should_render = (

                render_all_pages

                or

                _page_has_visual_content(
                    page
                )

                or

                page_number
                in
                scanned_pages
            )


            if should_render:

                page_image_path = (
                    render_dir
                    /
                    f"page_{page_number:03d}.png"
                )


                _render_page(
                    page=
                        page,

                    output_path=
                        page_image_path,

                    dpi=
                        render_dpi,
                )


                visuals.append(
                    PDFVisualItem(
                        page=
                            page_number,

                        kind=
                            "page_render",

                        path=
                            str(
                                page_image_path
                            ),
                    )
                )


    finally:

        doc.close()


    # =========================
    # 返回解析结果
    # =========================

    return PDFParseResult(

        source_file=
            str(
                pdf_path
            ),

        text=
            "\n".join(
                full_text_parts
            ).strip(),

        page_texts=
            page_texts,

        visuals=
            visuals,

        scanned_pages=
            scanned_pages,
    )