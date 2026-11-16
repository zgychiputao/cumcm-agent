import json
from pathlib import Path


def export_schema(model, filename):

    output_dir = Path("schema_json")
    output_dir.mkdir(exist_ok=True)

    schema = model.model_json_schema()

    path = output_dir / filename

    with open(
        path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            schema,
            f,
            ensure_ascii=False,
            indent=2
        )


if __name__ == "__main__":

    from schemas.subproblem_plan import SubproblemPlan

    export_schema(
        SubproblemPlan,
        "subproblem_plan.schema.json"
    )