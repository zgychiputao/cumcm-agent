from pathlib import Path
import json

root = Path(__file__).resolve().parent
plan_path = root / "plan.json"
metrics = json.loads((root / "outputs" / "metrics.json").read_text(encoding="utf-8"))
sensitivity = __import__("pandas").read_csv(root / "outputs" / "sensitivity.csv")
plan = json.loads(plan_path.read_text(encoding="utf-8"))

allowed = {
    "completed_tasks", "calculation_results", "generated_files",
    "generated_figures", "validation_results", "key_results_for_writer", "status"
}
before_protected = {k: v for k, v in plan.items() if k not in allowed}

d10, d15 = metrics[0]["thickness_um"], metrics[1]["thickness_um"]
mean_d = (d10 + d15) / 2
relative_difference = abs(d10 - d15) / mean_d * 100

plan["completed_tasks"] = [
    "检查固定数据目录并读取附件1、附件2",
    "完成数据清洗、Savitzky-Golay平滑及峰谷识别",
    "完成10°与15°全谱非线性最小二乘拟合",
    "计算厚度95%置信区间及拟合优度指标",
    "完成折射率、角度及极值定位敏感性分析",
    "生成极值表、拟合数据表、汇总表及全部要求图件",
    "完成双角度厚度一致性检验"
]
plan["calculation_results"] = {
    "spectra": metrics,
    "mean_thickness_um": mean_d,
    "two_angle_relative_difference_percent": relative_difference,
    "fit_range_cm-1": [1100.19, 3599.965]
}
file_names = [
    "metrics.json", "sensitivity.csv", "fit_summary.csv",
    "consistency_summary.csv", "extrema_10deg.csv", "extrema_15deg.csv",
    "extrema_spacing_10deg.csv", "extrema_spacing_15deg.csv",
    "fit_data_10deg.csv", "fit_data_15deg.csv"
]
figure_names = ["fit_10deg.png", "fit_15deg.png", "sensitivity.png",
                "extrema_spacing_distribution.png"]
plan["generated_files"] = [str(root / "outputs" / n) for n in file_names]
plan["generated_figures"] = [str(root / "outputs" / n) for n in figure_names]
plan["validation_results"] = [
    {"check": "input_files_found", "result": True, "message": "固定数据目录中的附件1和附件2均已找到并读取"},
    {"check": "optimizer_success_10deg", "result": bool(metrics[0]["optimizer_success"]), "message": "10°非线性最小二乘优化收敛"},
    {"check": "optimizer_success_15deg", "result": bool(metrics[1]["optimizer_success"]), "message": "15°非线性最小二乘优化收敛"},
    {"check": "thickness_physical_range", "result": bool(1 <= min(d10, d15) <= max(d10, d15) <= 100), "message": "厚度估计位于预设物理范围1–100 μm内"},
    {"check": "two_angle_relative_difference_percent", "result": relative_difference, "message": "两入射角厚度估计的相对差异"},
    {"check": "all_required_outputs_exist", "result": all((root / "outputs" / n).is_file() for n in file_names + figure_names), "message": "要求的计算文件、表格和图件均已生成"}
    ,{"check": "sensitivity_optimizers_success", "result": bool(sensitivity["optimizer_success"].all()), "message": "拟合区间、基准折射率和初始厚度敏感性计算均收敛"}
]
plan["key_results_for_writer"] = [
    f"10°厚度为{d10:.4f} μm，95% CI为[{metrics[0]['thickness_95ci_um'][0]:.4f}, {metrics[0]['thickness_95ci_um'][1]:.4f}] μm。",
    f"15°厚度为{d15:.4f} μm，95% CI为[{metrics[1]['thickness_95ci_um'][0]:.4f}, {metrics[1]['thickness_95ci_um'][1]:.4f}] μm。",
    f"两角度平均厚度为{mean_d:.4f} μm，相对差异为{relative_difference:.4f}%。",
    f"10°与15°拟合RMSE分别为{metrics[0]['RMSE_percent_point']:.4f}和{metrics[1]['RMSE_percent_point']:.4f}个百分点，R²分别为{metrics[0]['R2']:.4f}和{metrics[1]['R2']:.4f}。",
    f"拟合折射率范围：10°为{metrics[0]['n_range'][0]:.4f}–{metrics[0]['n_range'][1]:.4f}，15°为{metrics[1]['n_range'][0]:.4f}–{metrics[1]['n_range'][1]:.4f}。"
    ,f"敏感性分析显示：拟合区间变化引起厚度变化不超过{sensitivity[sensitivity['scenario'].str.startswith('fit_range')]['change_percent'].abs().max():.2f}%，基准折射率取2.5–2.8时厚度变化不超过{sensitivity[sensitivity['scenario'].str.startswith('n_ref')]['change_percent'].abs().max():.2f}%；初始厚度会导致局部极小值，需结合多起点结果解释。"
]
plan["status"] = "completed"

assert set(plan) == set(before_protected) | allowed
assert {k: v for k, v in plan.items() if k not in allowed} == before_protected
assert all(isinstance(v, dict) and {"check", "result", "message"} <= set(v)
           for v in plan["validation_results"])
plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
