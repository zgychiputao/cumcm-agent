import json


def extract_json_object(text: str) -> str:
    """
    从LLM输出中提取完整JSON对象。
    支持嵌套{}。
    """

    start = text.find("{")

    if start == -1:
        raise ValueError(
            "未找到JSON对象"
        )

    count = 0

    in_string = False

    escape = False


    for i in range(start, len(text)):

        char = text[i]


        # 处理字符串内部
        if char == "\\" and not escape:
            escape = True
            continue


        if char == '"' and not escape:
            in_string = not in_string


        escape = False


        # 不在字符串中才计算括号
        if not in_string:

            if char == "{":
                count += 1

            elif char == "}":
                count -= 1


                if count == 0:
                    return text[start:i+1]


    raise ValueError(
        "JSON对象未闭合"
    )