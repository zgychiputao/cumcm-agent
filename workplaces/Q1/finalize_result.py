from pathlib import Path
import json

root = Path(__file__).resolve().parent
metrics = json.loads((root / "outputs" / "metrics.json").read_text(encoding="utf-8"))
mean_d = sum(item["thickness_um"] for item in metrics) / len(metrics)
relative_difference = abs(metrics[0]["thickness_um"] - metrics[1]["thickness_um"]) / mean_d * 100
generated = [
    "outputs/metrics.json", "outputs/fit_summary.csv",
    "outputs/consistency_summary.csv", "outputs/sensitivity.csv",
    "outputs/extrema_10deg.csv", "outputs/extrema_15deg.csv",
    "outputs/fit_data_10deg.csv", "outputs/fit_data_15deg.csv",
    "outputs/fit_10deg.png", "outputs/fit_15deg.png", "outputs/sensitivity.png",
]

result = {
    "status": "completed",
    "completed_tasks": [
        "检查固定数据目录并读取附件1、附件2",
        "依据斯涅尔定律计算膜层内折射角",
        "平滑光谱并提取局部极大值、极小值及其序号",
        "利用相邻同类极值波数间隔初估厚度",
        "采用含弱色散折射率的单次反射干涉模型进行非线性最小二乘拟合",
        "分别计算10°和15°入射角下的厚度并进行一致性比较",
        "计算RMSE、MAE、R²、置信区间并完成敏感性分析",
    ],
    "key_calculation_results": {
        "spectra": metrics,
        "mean_thickness_um": mean_d,
        "two_angle_relative_difference_percent": relative_difference,
        "model_note": "采用 n(ν)=2.65+bz+cz² 的弱色散形式，并联合拟合缓变背景、振幅和干涉余弦项。",
    },
    "generated_files": [str((root / item).resolve()) for item in generated],
    "exceptions": [],
}

missing = [item for item in generated if not (root / item).is_file()]
if missing:
    result["status"] = "failed"
    result["exceptions"].append({"type": "missing_output", "files": missing})

(root / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"status": result["status"], "missing": missing}, ensure_ascii=False))
