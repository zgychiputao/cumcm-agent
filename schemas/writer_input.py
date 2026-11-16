from pydantic import BaseModel, Field
from typing import Any


class WriterInput(BaseModel):

    # 原始题目
    problem_statement: str


    # 每个小问最终方案
    final_plans: list[dict[str, Any]] = Field(
        default_factory=list
    )


    # 输出要求
    writing_requirements: list[str] = Field(
        default_factory=list
    )


    # 可选信息
    additional_context: dict[str, Any] = Field(
        default_factory=dict
    )