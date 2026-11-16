from typing import Any

from pydantic import BaseModel, Field


# =========================
# Coder验证结果
# =========================

class ValidationResult(BaseModel):

    # 检查项目名称
    check: str

    # 检查结果
    # 可以是:
    # True / False
    # 数值误差
    # 指标值
    # 文本说明
    result: Any

    # 补充说明
    message: str | None = None



# =========================
# Plan 主结构
# =========================

class Plan(BaseModel):

    # =========================
    # 基础信息
    # =========================

    subproblem_id: str

    problem_objective: str


    # =========================
    # Designer：最终解题决策
    # =========================

    final_model: str

    model_category: str

    model_selection_reason: list[str] = Field(
        default_factory=list
    )


    solution_strategy: str

    solution_steps: list[str] = Field(
        default_factory=list
    )


    # =========================
    # Designer → Coder
    # =========================

    coder_tasks: list[str] = Field(
        default_factory=list
    )


    required_calculations: list[str] = Field(
        default_factory=list
    )


    required_figures: list[str] = Field(
        default_factory=list
    )


    required_tables: list[str] = Field(
        default_factory=list
    )


    # =========================
    # Coder 执行后填充
    # =========================

    completed_tasks: list[str] = Field(
        default_factory=list
    )


    calculation_results: dict[str, Any] = Field(
        default_factory=dict
    )


    generated_files: list[str] = Field(
        default_factory=list
    )


    generated_figures: list[str] = Field(
        default_factory=list
    )


    validation_results: list[ValidationResult] = Field(
        default_factory=list
    )


    # =========================
    # 最终给 Writer 的有效信息
    # =========================

    key_results_for_writer: list[str] = Field(
        default_factory=list
    )


    explanation_points_for_writer: list[str] = Field(
        default_factory=list
    )


    # =========================
    # Plan 当前状态
    # =========================

    status: str = "pending"