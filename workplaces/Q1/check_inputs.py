import json
from pathlib import Path

import numpy as np
import openpyxl


WORKDIR = Path(__file__).resolve().parent
DATA_DIR = Path(r"C:\Users\15389\Documents\cumcm-agent\data")
PLAN_PATH = WORKDIR / "plan.json"


def inspect_workbook(path: Path) -> dict:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook[workbook.sheetnames[0]]
    rows = list(sheet.iter_rows(min_row=2, values_only=True))
    wave = np.asarray([row[0] for row in rows], dtype=float)
    reflectance = np.asarray([row[1] for row in rows], dtype=float)
    return {
        "file": str(path),
        "sheet": sheet.title,
        "data_rows": int(len(rows)),
        "columns": [sheet.cell(1, 1).value, sheet.cell(1, 2).value],
        "wavenumber_min_cm-1": float(np.nanmin(wave)),
        "wavenumber_max_cm-1": float(np.nanmax(wave)),
        "missing_wavenumber": int(np.isnan(wave).sum()),
        "missing_reflectance": int(np.isnan(reflectance).sum()),
        "nonfinite_values": int((~np.isfinite(wave)).sum() + (~np.isfinite(reflectance)).sum()),
        "reflectance_min_percent": float(np.nanmin(reflectance)),
        "reflectance_max_percent": float(np.nanmax(reflectance)),
    }


def main() -> None:
    candidates = sorted(
        path for path in DATA_DIR.rglob("*")
        if path.is_file() and path.suffix.lower() in {".xlsx", ".xls", ".csv", ".json", ".txt", ".pdf"}
    )
    workbooks = [inspect_workbook(path) for path in candidates if path.suffix.lower() == ".xlsx"]

    inventory = {
        "status": "blocked_missing_input",
        "checked_location": str(DATA_DIR),
        "files_found": [str(path) for path in candidates],
        "spectra": workbooks,
        "missing_inputs": [
            "各附件对应的入射角 θ",
            "各附件对应的掺杂载流子浓度 N_d",
            "外延层折射率色散模型或插值表 n(ν, N_d)",
            "衬底折射率 n_s",
        ],
        "blocking_reason": "既定厚度公式及全光谱模型均依赖 θ 与 n(ν,N_d)；群折射率 n_g 也必须由该色散关系求得。这些参数不能由仅含波数和反射率的单条光谱唯一确定。",
    }
    report_path = WORKDIR / "input_check.json"
    report_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")

    plan = json.loads(PLAN_PATH.read_text(encoding="utf-8"))
    plan["completed_tasks"] = [
        "已递归检查固定数据目录并定位附件1.xlsx至附件4.xlsx",
        "已读取四个工作簿并核验工作表、列名、数据行数、波数范围、缺失值和非有限值",
        "已对照既定方案检查入射角、载流子浓度、折射率色散模型及衬底折射率输入",
    ]
    plan["calculation_results"] = {
        "input_data_check": inventory,
        "quantitative_inversion": "未执行：缺少既定模型必需且不可由光谱唯一识别的材料与测量参数",
    }
    plan["generated_files"] = [str(report_path)]
    plan["generated_figures"] = []
    plan["validation_results"] = [
        {
            "check": "fixed_data_directory_checked",
            "result": True,
            "message": "已检查 C:\\Users\\15389\\Documents\\cumcm-agent\\data 中全部文件",
        },
        {
            "check": "four_spectral_attachments_found",
            "result": len(workbooks) == 4,
            "message": f"找到并读取 {len(workbooks)} 个xlsx光谱附件",
        },
        {
            "check": "required_model_inputs_available",
            "result": False,
            "message": "缺少 θ、N_d、n(ν,N_d) 和 n_s，无法执行既定定量厚度反演",
        },
        {
            "check": "parameter_identifiability",
            "result": False,
            "message": "仅凭波数-反射率光谱不能唯一确定厚度与折射率色散参数",
        },
    ]
    plan["key_results_for_writer"] = [
        "四个光谱附件均存在，每个工作簿含7469行数据（含首个反射率为0的数据点），而不是计划描述中的约470行。",
        "附件仅包含波数与反射率两列，未提供入射角、载流子浓度、外延层折射率模型/表和衬底折射率。",
        "在不改变既定模型且不新增未经授权假设的条件下，厚度定量反演不可执行，状态为blocked_missing_input。",
    ]
    plan["status"] = "blocked_missing_input"
    PLAN_PATH.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
