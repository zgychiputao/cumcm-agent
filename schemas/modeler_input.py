from pydantic import BaseModel

from schemas.problem_analysis import Subproblem
from schemas.data_profile import DataProfile


class ModelerInput(BaseModel):

    # 当前需要解决的小问
    subproblem: Subproblem


    # 当前可用数据描述
    data_profile: DataProfile | None = None


    # 前置问题产生的结果
    previous_results: list[str] = []


    # 额外限制
    extra_constraints: list[str] = []