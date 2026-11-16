from providers.deepseek import create_deepseek_model


def get_model(provider: str):

    if provider == "deepseek":
        return create_deepseek_model()

    raise ValueError(
        f"不支持的模型供应商: {provider}"
    )