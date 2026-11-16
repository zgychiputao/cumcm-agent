from typing import Literal

from pydantic import BaseModel, Field, model_validator


# =========================
# 拟合计划
# =========================

class FittingPlan(BaseModel):
    """
    参数拟合相关计划
    """

    # 需要拟合的目标变量
    target_variables: list[str] = Field(
        default_factory=list
    )

    # Modeler 已确定的拟合方法
    method: str

    # 参数如何估计
    parameter_estimation: list[str] = Field(
        default_factory=list
    )

    # 拟合结果需要检查的指标
    evaluation_metrics: list[str] = Field(
        default_factory=list
    )


# =========================
# 预测计划
# =========================

class PredictionPlan(BaseModel):
    """
    预测任务计划
    """

    # 预测对象
    prediction_target: str

    # 预测范围
    prediction_horizon: str

    # Modeler 已确定的预测方法
    method: str

    # 预测结果如何验证
    validation_strategy: list[str] = Field(
        default_factory=list
    )

    # 不确定性如何分析
    uncertainty_analysis: list[str] = Field(
        default_factory=list
    )


# =========================
# 优化计划
# =========================

class OptimizationPlan(BaseModel):
    """
    优化任务计划
    """

    # 决策变量
    decision_variables: list[str] = Field(
        default_factory=list
    )

    # 目标函数
    objective_functions: list[str] = Field(
        default_factory=list
    )

    # 约束条件
    constraints: list[str] = Field(
        default_factory=list
    )

    # Modeler 已确定的求解方法
    method: str


# =========================
# 评价计划
# =========================

class EvaluationPlan(BaseModel):
    """
    评价任务计划
    """

    # 被评价的对象
    evaluation_objects: list[str] = Field(
        default_factory=list
    )

    # 评价指标
    indicators: list[str] = Field(
        default_factory=list
    )

    # 如何形成评价结果
    method: str


# =========================
# 仿真计划
# =========================

class SimulationPlan(BaseModel):
    """
    仿真计划
    """

    # 仿真对象
    objects: list[str] = Field(
        default_factory=list
    )

    # 仿真参数
    parameters: list[str] = Field(
        default_factory=list
    )

    # 仿真方法
    method: str

    # 需要输出的结果
    outputs: list[str] = Field(
        default_factory=list
    )


# =========================
# 机理分析计划
# =========================

class MechanismPlan(BaseModel):
    """
    机理分析计划
    """

    # 研究对象
    entities: list[str] = Field(
        default_factory=list
    )

    # 对象之间的关系
    relationships: list[str] = Field(
        default_factory=list
    )

    # 机理建模方法或基本规律
    method: str

    # 局部机理假设
    assumptions: list[str] = Field(
        default_factory=list
    )


# =========================
# 可启用组件
# =========================

ComponentType = Literal[
    "fitting",
    "prediction",
    "optimization",
    "evaluation",
    "simulation",
    "mechanism",
]


# =========================
# Modeler统一输出
# =========================

class SubproblemPlan(BaseModel):

    # 当前小问编号
    subproblem_id: str

    # 当前小问需要解决的目标
    objective: str

    # 本方案实际包含哪些数学组件
    components: list[ComponentType]

    # 整体建模思路
    strategy_summary: str

    # 整体数学假设
    assumptions: list[str] = Field(
        default_factory=list
    )

    # 数学表达、变量关系、方程、
    # 目标函数、约束关系等
    mathematical_formulation: list[str] = Field(
        default_factory=list
    )

    # 交给 Coder 实现的计算任务
    computation_tasks: list[str] = Field(
        default_factory=list
    )

    # Coder / Reviewer 需要验证的内容
    validation_requirements: list[str] = Field(
        default_factory=list
    )

    # =====================
    # 专业子计划
    # =====================

    fitting: FittingPlan | None = None

    prediction: PredictionPlan | None = None

    optimization: OptimizationPlan | None = None

    evaluation: EvaluationPlan | None = None

    simulation: SimulationPlan | None = None

    mechanism: MechanismPlan | None = None


    # =====================
    # 组件一致性检查
    # =====================

    @model_validator(mode="after")
    def check_components(self):

        mapping = {
            "fitting": self.fitting,
            "prediction": self.prediction,
            "optimization": self.optimization,
            "evaluation": self.evaluation,
            "simulation": self.simulation,
            "mechanism": self.mechanism,
        }

        enabled_components = set(
            self.components
        )

        for name, value in mapping.items():

            if (
                name in enabled_components
                and value is None
            ):
                raise ValueError(
                    f"{name} 已启用但没有对应计划"
                )

            if (
                name not in enabled_components
                and value is not None
            ):
                raise ValueError(
                    f"{name} 未启用但存在计划"
                )

        return self