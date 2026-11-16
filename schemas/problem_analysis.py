from typing import Any

from pydantic import BaseModel, Field


# =========================
# 决策变量
# =========================

class Variable(BaseModel):

    name: str

    description: str



# =========================
# 约束条件
# =========================

class Constraint(BaseModel):

    name: str

    description: str



# =========================
# 子问题
# =========================

class Subproblem(BaseModel):

    id: str

    description: str

    requirements: list[str] = Field(
        default_factory=list
    )

    variables: list[Variable] = Field(
        default_factory=list
    )

    constraints: list[Constraint] = Field(
        default_factory=list
    )

    data_requirements: list[str] = Field(
        default_factory=list
    )

    expected_outputs: list[str] = Field(
        default_factory=list
    )



# =========================
# 问题依赖关系
# =========================

class Dependency(BaseModel):

    source: str

    target: str

    reason: str



# =========================
# Analyst输出
# =========================

class ProblemAnalysis(BaseModel):

    problem_summary: str

    background: str

    overall_objective: str


    # 子问题列表

    subproblems: list[Subproblem] = Field(
        default_factory=list
    )


    # 明确依赖

    explicit_dependencies: list[Dependency] = Field(
        default_factory=list
    )


    # 潜在依赖

    potential_dependencies: list[Dependency] = Field(
        default_factory=list
    )


    # 局限性

    limitations: list[str] = Field(
        default_factory=list
    )