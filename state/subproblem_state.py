from typing import Optional

from enum import Enum

from pydantic import BaseModel

from schemas.problem_analysis import Subproblem


class SubproblemStatus(str, Enum):
    WAITING = "waiting"
    READY = "ready"
    MODELING = "modeling"
    CODING = "coding"
    REVIEWING = "reviewing"
    FINISHED = "finished"
    FAILED = "failed"


class SubproblemState(BaseModel):
    subproblem_id: str

    problem: Subproblem

    status: SubproblemStatus = SubproblemStatus.WAITING

    available_data: list[str] = []

    previous_results: list[str] = []