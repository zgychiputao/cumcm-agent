from pathlib import Path

import pandas as pd

from schemas.data_profile import (
    ColumnProfile,
    DataProfile,
    SheetProfile,
)


def _profile_dataframe(
    df: pd.DataFrame,
    sheet_name: str,
) -> SheetProfile:
    """
    分析一个 DataFrame 的基本结构。
    """

    column_profiles = []

    # =========================
    # 1. 分析每一列的基本信息
    # =========================

    for column in df.columns:
        series = df[column]

        missing_count = int(
            series.isna().sum()
        )

        unique_count = int(
            series.nunique(
                dropna=True
            )
        )

        non_null_count = int(
            series.notna().sum()
        )

        if non_null_count == 0:
            unique_ratio = 0.0
        else:
            unique_ratio = (
                unique_count
                / non_null_count
            )

        sample_values = (
            series
            .dropna()
            .head(5)
            .astype(str)
            .tolist()
        )

        column_profile = ColumnProfile(
            name=str(column),
            dtype=str(series.dtype),
            missing_count=missing_count,
            unique_count=unique_count,
            unique_ratio=unique_ratio,
            sample_values=sample_values,
        )

        column_profiles.append(
            column_profile
        )

    # =========================
    # 2. 数值列基础统计
    # =========================

    numeric_summary = {}

    numeric_df = df.select_dtypes(
        include="number"
    )

    for column in numeric_df.columns:
        series = numeric_df[column]

        numeric_summary[str(column)] = {
            "min": _safe_float(series.min()),
            "max": _safe_float(series.max()),
            "mean": _safe_float(series.mean()),
            "std": _safe_float(series.std()),
            "median": _safe_float(series.median()),
        }

    # =========================
    # 3. 生成 SheetProfile
    # =========================

    return SheetProfile(
        name=sheet_name,
        rows=len(df),
        columns=len(df.columns),
        duplicate_rows=int(df.duplicated().sum()),
        column_profiles=column_profiles,
        numeric_summary=numeric_summary,
    )


def _safe_float(value):
    """
    把 pandas/numpy 数值转换成普通 Python float。
    缺失值转换成 None。
    """

    if pd.isna(value):
        return None

    return float(value)


def profile_data_file(
    file_path: str,
) -> DataProfile:
    """
    读取 CSV 或 XLSX 文件，并生成客观的数据概况。

    此函数只读取数据，不会修改原文件。
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(
            f"文件不存在: {file_path}"
        )

    if not path.is_file():
        raise ValueError(
            f"指定路径不是文件: {file_path}"
        )

    suffix = path.suffix.lower()

    sheets = []

    if suffix == ".csv":
        df = pd.read_csv(path)

        sheets.append(
            _profile_dataframe(
                df,
                sheet_name="CSV",
            )
        )

    elif suffix == ".xlsx":
        excel_file = pd.ExcelFile(path)

        for sheet_name in excel_file.sheet_names:
            df = pd.read_excel(
                path,
                sheet_name=sheet_name,
            )

            sheets.append(
                _profile_dataframe(
                    df,
                    sheet_name=sheet_name,
                )
            )

    else:
        raise ValueError(
            f"暂不支持的数据文件格式: {suffix}"
        )

    return DataProfile(
        file_path=str(path),
        file_type=suffix,
        sheets=sheets,
    )