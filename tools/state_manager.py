import json
from pathlib import Path


def save_schema_output(
    name: str,
    data,
    folder="outputs"
):

    path = Path(folder)

    path.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = path / f"{name}.json"

    file_path.write_text(
        json.dumps(
            data.model_dump(),
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print(f"Schema已保存: {file_path}")