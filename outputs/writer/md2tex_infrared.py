# -*- coding: utf-8 -*-
"""将 paper.md 转换为 paper.tex（红外干涉光谱外延层厚度反演论文）

针对当前 paper.md 定制的转换逻辑：
1) 标题/摘要独占一页；一~七章、参考文献、附录均用 \section*/subsection* 原样编号
   （标题文字中已含“一、问题重述”等汉语编号与“5.1”等小标题编号）。
2) 表格：表头行与数据行按 Markdown 分隔符还原 l/c/r 对齐；标题为表上
   “表3-x / 表x”文本（表内字体 \small）；插图标题在图片下方。
3) 符号说明表：原本“符号/含义”两列 -> 四列（符号/含义/符号/含义），相邻两行并排。
4) 附录代码用 lstlisting；对代码块中可能缺字形的 Unicode 上下标/μ 做 ASCII 归一。
5) 论文用到的图统一复制到 figs/ 目录，用相对路径引用。
"""
import re
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "paper.md")
OUT = os.path.join(HERE, "paper.tex")
FIGDIR = os.path.join(HERE, "figs")
os.makedirs(FIGDIR, exist_ok=True)

PRE = r"""% 基于红外干涉光谱的外延层厚度反演模型
\documentclass[12pt]{ctexart}
\usepackage[margin=2.5cm]{geometry}
\usepackage{amsmath,amssymb}
\usepackage{booktabs}
\usepackage{graphicx}
\usepackage{caption}
\usepackage{float}
\usepackage{verbatim}
\usepackage{array}
\usepackage{multirow}
\usepackage{setspace}
\usepackage[hyphens]{url}
\usepackage{xcolor}
\usepackage{listings}
\usepackage{enumitem}
\usepackage{newunicodechar}

% 等宽字体（用于 lstlisting）：Courier New 含希腊字母/符号，SimSun 提供中文
\setmonofont{Courier New}
\setCJKmonofont{SimSun}

% 正文/代码中可能残留的 Unicode 字符兜底
\newunicodechar{μ}{\ensuremath{\mu}}
\newunicodechar{°}{$^\circ$}
\newunicodechar{±}{$\pm$}
\newunicodechar{−}{$-$}
\newunicodechar{≥}{$\geq$}
\newunicodechar{¹}{\textsuperscript{1}}
\newunicodechar{²}{\textsuperscript{2}}
\newunicodechar{³}{\textsuperscript{3}}
\newunicodechar{⁻}{\textsuperscript{-}}

\captionsetup{font=small}
\setstretch{1.5}
\renewcommand{\arraystretch}{1.25}
\ctexset{section={format={\centering\zihao{4}\heiti}}}
\ctexset{subsection={format={\zihao{-4}\heiti}}}
\ctexset{subsubsection={format={\zihao{5}\heiti}}}

\lstset{
  basicstyle=\ttfamily\footnotesize,
  breaklines=true,
  frame=single,
  numbers=left,
  numberstyle=\tiny\color{gray},
  showstringspaces=false,
  tabsize=4,
  columns=fullflexible,
}

\begin{document}

\begin{center}
{\zihao{3}\heiti 基于红外干涉光谱的外延层厚度反演模型}
\end{center}
\vspace{0.8em}

\pagestyle{plain}
"""

TITLE = "基于红外干涉光谱的外延层厚度反演模型"

_SUP = {'⁰': '0', '¹': '1', '²': '2', '³': '3', '⁴': '4',
        '⁵': '5', '⁶': '6', '⁷': '7', '⁸': '8', '⁹': '9',
        '⁻': '-', '⁺': '+'}
_SUB = {'₀': '0', '₁': '1', '₂': '2', '₃': '3', '₄': '4',
        '₅': '5', '₆': '6', '₇': '7', '₈': '8', '₉': '9'}
_SUPCH = '⁰¹²³⁴⁵⁶⁷⁸⁹⁻⁺'
_SUBCH = '₀₁₂₃₄₅₆₇₈₉'
# 需要复制/映射的图片（源 basename -> figs 目录下 ASCII 名）
IMG_RENAME = {
    "附件3_fit_residual.png": "si_10deg_fit.png",
    "附件4_fit_residual.png": "si_15deg_fit.png",
}


def text_conv(p):
    """普通文本段（已剔除 $...$ 行内公式）的特殊字符/转义处理。"""
    p = p.replace("–", "--").replace("—", "---")
    p = p.replace("−", "$-$").replace("°", "$^\\circ$")
    p = p.replace("±", "$\\pm$").replace("≥", "$\\geq$")
    p = p.replace("μ", "$\\mu$")

    def _sup(m):
        return "\\textsuperscript{" + "".join(_SUP.get(c, c) for c in m.group(0)) + "}"

    def _sub(m):
        return "\\textsubscript{" + "".join(_SUB.get(c, c) for c in m.group(0)) + "}"

    p = re.sub("[" + _SUPCH + "]+", _sup, p)
    p = re.sub("[" + _SUBCH + "]+", _sub, p)
    # LaTeX 特殊字符转义（在注入的 \textsuperscript 等命令之后做，安全）
    p = p.replace("%", "\\%").replace("#", "\\#")
    p = p.replace("&", "\\&").replace("_", "\\_")
    return p


def math_conv(inner):
    """行内公式 / 显示公式内容的少量修正。"""
    inner = inner.replace("°", "^\\circ").replace("−", "-")
    inner = inner.replace("±", "\\pm").replace("×", "\\times")
    return inner


def fmt(text):
    """处理一段可能含 **加粗**、$行内公式$、特殊字符的正文文本。"""
    text = re.sub(r"\*\*([^*\n]+)\*\*", r"\\textbf{\1}", text)
    parts = re.split(r"(\$[^$\n]*\$)", text)
    res = []
    for idx, part in enumerate(parts):
        if part == "":
            continue
        if idx % 2 == 1:
            res.append("$" + math_conv(part[1:-1]) + "$")
        else:
            res.append(text_conv(part))
    return "".join(res)


def code_norm(line):
    """lstlisting 内容：把可能缺字形的 Unicode 上下标/Greek 换成 ASCII。"""
    line = line.replace("μ", "u")          # μm -> um（与附录其余代码风格一致）
    line = line.replace("⁻¹", "^-1").replace("⁻", "-").replace("¹", "1")
    line = line.replace("²", "^2").replace("³", "^3")
    return line


def emit_symbol_table():
    """把收集到的两列符号说明行合并为四列输出。"""
    global symbol_cap_on, pending_table_title
    symbol_cap_on = False
    pending_table_title = None
    rows = list(symbol_rows)
    symbol_rows.clear()
    colspec = (
        ">{\\centering\\arraybackslash}p{2.2cm}"
        ">{\\raggedright\\arraybackslash}p{4.7cm}"
        ">{\\centering\\arraybackslash}p{2.2cm}"
        ">{\\raggedright\\arraybackslash}p{4.7cm}"
    )
    out.append("\\begin{table}[H]")
    out.append("\\centering")
    out.append("\\small")
    out.append("\\setlength{\\tabcolsep}{5pt}")
    out.append("\\begin{tabular}{" + colspec + "}")
    out.append("\\toprule")
    out.append("\\multicolumn{1}{c}{符号} & \\multicolumn{1}{c}{含义}"
               " & \\multicolumn{1}{c}{符号} & \\multicolumn{1}{c}{含义} \\\\")
    out.append("\\midrule")
    k = 0
    while k < len(rows):
        a = rows[k]
        b = rows[k + 1] if k + 1 < len(rows) else None
        if b is None:
            out.append(fmt(a[0]) + " & " + fmt(a[1]) + " & & \\\\")
        else:
            out.append(fmt(a[0]) + " & " + fmt(a[1])
                       + " & " + fmt(b[0]) + " & " + fmt(b[1]) + r" \\")
        k += 2
    out.append("\\bottomrule")
    out.append("\\end{tabular}")
    out.append("\\end{table}")
    emit_blank()


def heading_level(n, in_appendix):
    """返回 LaTeX 标题命令：n 为 md 井号个数。"""
    if in_appendix:
        if n <= 1:
            return "section"
        if n == 2:
            return "subsection"
        return "subsubsection"
    if n <= 2:
        return "section"
    if n == 3:
        return "subsection"
    return "subsubsection"


with open(SRC, "r", encoding="utf-8") as f:
    lines = f.read().split("\n")
N = len(lines)

out = []
out.append(PRE)
buf = []            # 普通段落缓冲
mode = "normal"     # normal / code / mathblock / table
in_abstract = False
in_appendix = False
ref_mode = False
pending_table_title = None      # 表题文本
pending_image = None            # (caption_text, fig_target)
symbol_rows = []                # 符号说明表 2 列原文行
symbol_cap_on = False           # 正在收集符号表
pushed_figs = set()
copied_figs = {}


def flush_para():
    """把缓冲的普通段落按 Markdown 空行切分输出，段落间留空行。"""
    global buf
    if not buf:
        return
    # 连续非空行视为同一段；空行分隔
    para = []
    for ln in buf:
        s = ln.strip()
        if s == "":
            if para:
                out.append(fmt(" ".join(para)))
                para = []
        else:
            para.append(s)
    if para:
        out.append(fmt(" ".join(para)))
    buf = []
    emit_blank()


def emit_blank():
    if out and out[-1] != "":
        out.append("")


def ensure_image(src):
    """复制图片到 figs/ 并返回相对引用路径。"""
    base = os.path.basename(src)
    target = IMG_RENAME.get(base, base)
    if not re.search(r"[^\x00-\x7f]", target):
        pass
    dest = os.path.join(FIGDIR, target)
    if base not in pushed_figs:
        if os.path.exists(src):
            shutil.copy(src, dest)
        else:
            print("[warn] 图片不存在:", src)
        pushed_figs.add(base)
    return "figs/" + target


i = 0
while i < N:
    line = lines[i]
    stripped = line.strip()

    # ---------- 代码块内部 ----------
    if mode == "code":
        if stripped.startswith("```"):
            out.append("\\end{lstlisting}")
            emit_blank()
            mode = "normal"
        elif stripped.startswith("def nonlinear_refinement("):
            # paper.md 在附录 B.3 处被截断（原文件在该函数中段中断），收尾并注明
            out.append("# ===== 注：paper.md 源文件在 'def nonlinear_refinement' 处截断，")
            out.append("#      以下附录 B.3 代码未完整收录 ===== ")
            out.append("\\end{lstlisting}")
            emit_blank()
            mode = "done"
        else:
            out.append(code_norm(line))
        i += 1
        continue

    if mode == "done":
        break

    # ---------- 显示公式内部 ----------
    if mode == "mathblock":
        if stripped == "$$":
            out.append("\\]")
            mode = "normal"
        else:
            out.append(math_conv(line))
        i += 1
        continue

    # ---------- 表格体内部 ----------
    if mode == "table":
        if stripped.startswith("|"):
            cells = [c.strip() for c in stripped.split("|")]
            if cells and cells[0] == "":
                cells = cells[1:]
            if cells and cells[-1] == "":
                cells = cells[:-1]
            if symbol_cap_on:
                symbol_rows.append(cells)
            else:
                out.append(" & ".join(fmt(c) for c in cells) + r" \\")
        else:
            # 表格结束
            mode = "normal"
            if symbol_cap_on:
                symbol_cap_on = False
                emit_symbol_table()
            else:
                out.append("\\bottomrule")
                out.append("\\end{tabular}")
                out.append("\\end{table}")
                emit_blank()
        i += 1
        continue

    # ---------- 空行 ----------
    if stripped == "":
        flush_para()
        i += 1
        continue

    # ---------- 代码块开始 ----------
    if stripped.startswith("```"):
        flush_para()
        lang = stripped[3:].strip()
        if lang:
            lng = "Python" if lang.lower() in ("python", "py") else lang
            out.append("\\begin{lstlisting}[language=" + lng + "]")
        else:
            out.append("\\begin{lstlisting}")
        mode = "code"
        i += 1
        continue

    # ---------- 分隔线 ----------
    if stripped == "---":
        flush_para()
        i += 1
        continue

    # ---------- 标题 ----------
    m = re.match(r"^(#{1,6})\s+(.*)$", line)
    if m:
        flush_para()
        title = m.group(2).strip()
        n = len(m.group(1))
        if title == TITLE:
            i += 1
            continue
        # 摘要环境
        if title == "摘要":
            out.append("\\begin{abstract}")
            out.append("\\setstretch{1.3}")
            out.append("\\noindent")
            in_abstract = True
            i += 1
            continue
        if in_abstract:
            out.append("\\end{abstract}")
            out.append("\\newpage")
            in_abstract = False
        # 参考文献
        if title == "参考文献":
            out.append("\\section*{参考文献}")
            emit_blank()
            ref_mode = True
            i += 1
            continue
        # 附录根
        if title == "附录":
            in_appendix = True
            out.append("\\section*{附录}")
            emit_blank()
            i += 1
            continue
        cmd = heading_level(n, in_appendix)
        out.append("\\%s*{%s}" % (cmd, fmt(title)))
        emit_blank()
        i += 1
        continue

    # ---------- 参考文献条目 ----------
    if ref_mode:
        mref = re.match(r"^\[(\d+)\]\s+(.*)$", stripped)
        if mref:
            refs = []
            j = i
            while j < N:
                sj = lines[j].strip()
                if sj == "":
                    j += 1
                    continue
                mj = re.match(r"^\[(\d+)\]\s+(.*)$", sj)
                if mj:
                    refs.append(fmt(mj.group(2)))
                    j += 1
                else:
                    break
            out.append("\\begin{enumerate}[label={[\\arabic*]},leftmargin=2.2em,itemsep=0pt]")
            for r in refs:
                out.append("\\item " + r)
            out.append("\\end{enumerate}")
            emit_blank()
            ref_mode = False
            i = j
            continue
        else:
            ref_mode = False

    # ---------- 表题（表题行单独成行，表题后跟空行再接表格） ----------
    mcap = re.match(r"^\*?\*?表\s*\d+([-—]\d+)?[^\n]*$", stripped)
    if mcap and ("表" == stripped[0] or stripped.startswith("**表")):
        j = i + 1
        while j < N and lines[j].strip() == "":
            j += 1
        if j < N and lines[j].strip().startswith("|"):
            flush_para()
            pending_table_title = stripped.strip("*").strip()
            i += 1
            continue

    # ---------- 图片 ----------
    mimg = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)\s*$", line)
    if mimg:
        flush_para()
        cap = mimg.group(1).strip()
        src = mimg.group(2).replace("\\", "/")
        out.append("\\begin{figure}[H]")
        out.append("\\centering")
        out.append("\\includegraphics[width=0.78\\textwidth]{" + ensure_image(src) + "}")
        out.append("\\caption*{" + fmt(cap) + "}")
        out.append("\\end{figure}")
        emit_blank()
        i += 1
        continue

    # ---------- 表格开始 ----------
    if stripped.startswith("|"):
        nxt = lines[i + 1].strip() if i + 1 < N else ""
        if re.match(r"^\|[\s:\-|]+\|$", nxt):
            flush_para()
            head = [c.strip() for c in stripped.split("|")]
            if head and head[0] == "":
                head = head[1:]
            if head and head[-1] == "":
                head = head[:-1]
            sep_cells = [c.strip() for c in nxt.split("|")]
            if sep_cells and sep_cells[0] == "":
                sep_cells = sep_cells[1:]
            if sep_cells and sep_cells[-1] == "":
                sep_cells = sep_cells[:-1]
            ncol = len(head)
            is_symbol = (ncol == 2 and head[0] == "符号" and head[1] == "含义")

            if is_symbol:
                # 符号说明表：两列 -> 四列（符号/含义/符号/含义）
                symbol_rows.clear()
                symbol_cap_on = True
                mode = "table"
                i += 2
                continue

            colspec = []
            for tok in sep_cells:
                if tok.startswith(":") and tok.endswith(":"):
                    colspec.append("c")
                elif tok.endswith(":"):
                    colspec.append("r")
                elif tok.startswith(":"):
                    colspec.append("l")
                else:
                    colspec.append("c")
            if pending_table_title:
                cap = pending_table_title
                pending_table_title = None
            else:
                cap = None
            out.append("\\begin{table}[H]")
            out.append("\\centering")
            out.append("\\small")
            if cap is not None:
                out.append("\\caption*{" + fmt(cap) + "}")
            out.append("\\begin{tabular}{" + "".join(colspec) + "}")
            out.append("\\toprule")
            out.append(" & ".join(fmt(c) for c in head) + r" \\")
            mode = "table"
            i += 2
            continue
        # 单独的 | 行（非表格）：按普通段落处理
        buf.append(line.rstrip())
        i += 1
        continue

    # ---------- 有序列表 ----------
    if re.match(r"^\d+\.\s", stripped):
        flush_para()
        items = []
        while i < N:
            s = lines[i].strip()
            if s == "":
                i += 1
                continue
            m2 = re.match(r"^(\d+)\.\s+(.*)$", s)
            if m2:
                items.append(fmt(m2.group(2)))
                i += 1
            else:
                break
        out.append("\\begin{enumerate}[itemsep=0pt,topsep=3pt]")
        for it in items:
            out.append("\\item " + it)
        out.append("\\end{enumerate}")
        emit_blank()
        continue

    # ---------- 显示公式 ----------
    if stripped.startswith("$$"):
        flush_para()
        if len(stripped) > 2 and stripped.endswith("$$"):
            out.append("\\[")
            out.append(math_conv(stripped[2:-2].strip()))
            out.append("\\]")
            emit_blank()
            i += 1
            continue
        else:
            out.append("\\[")
            mode = "mathblock"
            i += 1
            continue

    # ---------- 普通段落 ----------
    buf.append(line.rstrip())
    i += 1

# 收尾
flush_para()
if mode == "table":
    if symbol_cap_on:
        emit_symbol_table()
    else:
        out.append("\\bottomrule")
        out.append("\\end{tabular}")
        out.append("\\end{table}")
elif mode == "mathblock":
    out.append("\\]")
elif mode == "code":
    out.append("\\end{lstlisting}")

out.append("\\end{document}")

# 去除连续多个空行
res = []
for ln in out:
    if ln == "" and res and res[-1] == "":
        continue
    res.append(ln)
res.append("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(res))

print("转换完成:", OUT)
print("输出行数:", len(res))
