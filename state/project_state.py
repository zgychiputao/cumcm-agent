from typing import Optional

from pydantic import BaseModel

from schemas.problem_analysis import ProblemAnalysis


class ProjectState(BaseModel):
    problem_file: str

    problem_analysis: Optional[ProblemAnalysis] = None
    