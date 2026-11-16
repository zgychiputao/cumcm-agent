# 表格排版规范

数学建模论文中的普通数据表优先采用规范三线表。

推荐使用：

booktabs

基本结构：

\begin{table}[htbp]
\centering
\caption{...}
\begin{tabular}{...}
\toprule
...
\midrule
...
\bottomrule
\end{tabular}
\end{table}

## 表题

表题置于表格下方。

## 宽表

表格宽度超过正文区域时，可：

1. 使用 tabularx；
2. 调整列宽；
3. 使用较小字号；
4. 必要时使用 resizebox。

不得简单让表格越过页边距。

## 长表

跨页长表优先使用 longtable。

## 数据原则

不得修改原 Markdown 表格中的：

- 数值；
- 单位；
- 行列关系；
- 统计结果。

只能调整排版。