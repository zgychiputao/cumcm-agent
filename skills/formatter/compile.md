# XeLaTeX 编译规范

最终生成的 LaTeX 必须以 XeLaTeX 为目标编译器。

不得依赖 pdfLaTeX 的中文处理方式。

## 基本要求

输出必须是完整独立文档，包括必要的：

- documentclass；
- 中文支持；
- geometry；
- graphicx；
- booktabs；
- longtable；
- tabularx；
- amsmath；
- amssymb；
- float；
- caption；
- xcolor；
- 代码排版相关宏包。

只加载实际需要的宏包。

## 编译目标

目标命令为：

latexmk -xelatex paper.tex

Formatter 应尽量保证第一次输出即可成功编译。

不得输出 Markdown 代码围栏。

不得在 \end{document} 后输出任何解释文字。