from pydantic import BaseModel


class ColumnProfile(BaseModel):
    name: str
    dtype: str
    missing_count: int
    unique_count: int
    unique_ratio: float
    sample_values: list[str]


class SheetProfile(BaseModel):
    name: str
    rows: int
    columns: int
    duplicate_rows: int
    column_profiles: list[ColumnProfile]
    numeric_summary: dict[str, dict[str, float | None]]


class DataProfile(BaseModel):
    file_path: str
    file_type: str
    sheets: list[SheetProfile]