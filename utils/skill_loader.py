from pathlib import Path


def load_writer_skill():

    skill_dir = Path("skills/writer")

    files = [
        "structure.md",
        "abstract.md",
        "problem_analysis.md",
        "model_building.md",
        "problem_restatement_skill.md",
        "evaluation.md"
    ]

    content = ""

    for file in files:

        path = skill_dir / file

        if path.exists():

            content += "\n\n"
            content += "="*30
            content += f"\n{file}\n"
            content += "="*30
            content += "\n"

            content += path.read_text(
                encoding="utf-8"
            )


    return content