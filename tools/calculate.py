import ast
import operator

DESCRIPTION = "Calculate an arithmetic expression."

PARAMETERS = {
    "type": "object",
    "properties": {
        "expression": {
            "type": "string",
            "description": "For example: (12 + 8) * 3 / 4",
        },
    },
    "required": ["expression"],
}

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def _evaluate(node):
    """Evaluate a parsed expression, allowing only numbers and arithmetic."""
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPERATORS:
        return OPERATORS[type(node.op)](_evaluate(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in OPERATORS:
        left, right = _evaluate(node.left), _evaluate(node.right)
        # Huge powers would freeze the program
        if isinstance(node.op, ast.Pow) and (abs(left) > 1e100 or abs(right) > 100):
            raise ValueError("power is too large")
        return OPERATORS[type(node.op)](left, right)
    raise ValueError("only numbers and + - * / // % ** are allowed")


def run(expression):
    """Work out an arithmetic expression without using eval()."""
    if len(expression) > 200:
        raise ValueError("expression is too long")
    return _evaluate(ast.parse(expression, mode="eval").body)
