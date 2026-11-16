from pydantic import BaseModel, Field


class CoderInput(BaseModel):

    subproblem_plan_file: str

    data_files: list[str] = Field(
        default_factory=list
    )

    workspace: str