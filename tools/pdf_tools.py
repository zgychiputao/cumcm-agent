from pathlib import Path

import pymupdf

from agents import function_tool


# =========================
# 获取 PDF 页数
# =========================

@function_tool
def get_pdf_page_count(
    pdf_path: str,
) -> int:
    """
    获取 PDF 文件总页数。

    参数：
    - pdf_path：PDF 文件路径

    返回：
    - PDF 总页数
    """

    path = Path(
        pdf_path
    ).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"PDF文件不存在：{path}"
        )

    doc = pymupdf.open(
        path
    )

    try:

        return len(doc)

    finally:

        doc.close()


# =========================
# 读取指定 PDF 页面文字
# =========================

@function_tool
def read_pdf_page(
    pdf_path: str,
    page_number: int,
) -> str:
    """
    读取 PDF 指定页面的原始文本内容。

    page_number 使用正常页码：
    - 第1页 -> page_number=1
    - 第2页 -> page_number=2

    参数：
    - pdf_path：PDF 文件路径
    - page_number：页码

    返回：
    - 该页提取出的原始文本
    """

    path = Path(
        pdf_path
    ).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"PDF文件不存在：{path}"
        )

    doc = pymupdf.open(
        path
    )

    try:

        total_pages = len(doc)

        if (
            page_number < 1
            or
            page_number > total_pages
        ):

            raise ValueError(
                f"页码超出范围："
                f"{page_number}，"
                f"PDF共{total_pages}页"
            )

        page = doc[
            page_number - 1
        ]

        text = page.get_text(
            "text"
        )

        return text

    finally:

        doc.close()


# =========================
# 渲染指定 PDF 页面
# =========================

@function_tool
def render_pdf_page(
    pdf_path: str,
    page_number: int,
    output_dir: str,
    dpi: int = 180,
) -> str:
    """
    将 PDF 指定页面完整渲染为 PNG 图片。

    该工具不会解释页面内容，
    只负责把原始页面转换为图片。

    参数：
    - pdf_path：PDF 文件路径
    - page_number：页码
    - output_dir：图片保存目录
    - dpi：渲染分辨率，默认180

    返回：
    - 生成的 PNG 图片完整路径
    """

    path = Path(
        pdf_path
    ).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"PDF文件不存在：{path}"
        )

    output_path_dir = Path(
        output_dir
    ).resolve()

    output_path_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    doc = pymupdf.open(
        path
    )

    try:

        total_pages = len(doc)

        if (
            page_number < 1
            or
            page_number > total_pages
        ):

            raise ValueError(
                f"页码超出范围："
                f"{page_number}，"
                f"PDF共{total_pages}页"
            )

        page = doc[
            page_number - 1
        ]

        # PDF 默认采用 72 DPI。
        #
        # 例如：
        #
        # dpi = 180
        #
        # zoom = 180 / 72 = 2.5
        #
        # 即按照原始页面尺寸的 2.5 倍
        # 渲染为像素图片。

        zoom = dpi / 72

        matrix = pymupdf.Matrix(
            zoom,
            zoom
        )

        pix = page.get_pixmap(
            matrix=matrix,
            alpha=False
        )

        image_path = (
            output_path_dir
            /
            f"page_{page_number:03d}.png"
        )

        pix.save(
            str(image_path)
        )

        return str(
            image_path
        )

    finally:

        doc.close()


# =========================
# 提取指定 PDF 页面内嵌图片
# =========================

@function_tool
def extract_pdf_images(
    pdf_path: str,
    page_number: int,
    output_dir: str,
) -> list[str]:
    """
    提取 PDF 指定页面中的原始内嵌图片。

    只负责提取 PDF 中真正嵌入的位图文件，
    不对图片进行解释、分类或语义分析。

    参数：
    - pdf_path：PDF 文件路径
    - page_number：页码
    - output_dir：图片保存目录

    返回：
    - 所有成功提取图片的路径列表
    """

    path = Path(
        pdf_path
    ).resolve()

    if not path.is_file():
        raise FileNotFoundError(
            f"PDF文件不存在：{path}"
        )

    output_path_dir = Path(
        output_dir
    ).resolve()

    output_path_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    doc = pymupdf.open(
        path
    )

    extracted_files = []

    try:

        total_pages = len(doc)

        if (
            page_number < 1
            or
            page_number > total_pages
        ):

            raise ValueError(
                f"页码超出范围："
                f"{page_number}，"
                f"PDF共{total_pages}页"
            )

        page = doc[
            page_number - 1
        ]

        images = page.get_images(
            full=True
        )

        # =========================
        # 防止同一个 xref 被重复提取
        # =========================

        seen_xrefs = set()

        for index, image_info in enumerate(
            images,
            start=1
        ):

            # image_info[0]
            # 是该图片在 PDF 内部的 xref 编号

            xref = image_info[0]

            if xref in seen_xrefs:
                continue

            seen_xrefs.add(
                xref
            )

            try:

                image_data = doc.extract_image(
                    xref
                )

            except Exception:
                continue

            image_bytes = image_data[
                "image"
            ]

            extension = image_data.get(
                "ext",
                "png"
            )

            image_path = (
                output_path_dir
                /
                (
                    f"page_"
                    f"{page_number:03d}"
                    f"_image_"
                    f"{index:02d}"
                    f".{extension}"
                )
            )

            image_path.write_bytes(
                image_bytes
            )

            extracted_files.append(
                str(
                    image_path
                )
            )

        return extracted_files

    finally:

        doc.close()