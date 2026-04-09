def calculator(a: float, b: float, operator: str) -> str:
    """简单的四则运算"""
    try:
        if operator == "+":
            return str(a + b)
        elif operator == "-":
            return str(a - b)
        elif operator == "*":
            return str(a * b)
        elif operator == "/":
            if b == 0:
                return "错误：除数不能为零"
            return str(a / b)
        else:
            return f"不支持的运算符: {operator}"
    except Exception as e:
        return f"计算错误: {e}"
