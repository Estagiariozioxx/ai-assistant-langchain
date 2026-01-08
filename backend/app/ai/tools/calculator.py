
from __future__ import annotations

import ast
import math
import operator as op
from typing import Any

from langchain.tools import tool


_ALLOWED_BINOPS = {
    ast.Add: op.add,
    ast.Sub: op.sub,
    ast.Mult: op.mul,
    ast.Div: op.truediv,
    ast.FloorDiv: op.floordiv,
    ast.Mod: op.mod,
    ast.Pow: op.pow,
}

_ALLOWED_UNARYOPS = {
    ast.UAdd: op.pos,
    ast.USub: op.neg,
}

_ALLOWED_NAMES = {
    # constantes
    "pi": math.pi,
    "e": math.e,
    # funções comuns
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "fabs": math.fabs,
    "floor": math.floor,
    "ceil": math.ceil,
}


def _safe_eval(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _safe_eval(node.body)

    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return float(node.value)

    if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
        left = _safe_eval(node.left)
        right = _safe_eval(node.right)
        return float(_ALLOWED_BINOPS[type(node.op)](left, right))

    if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARYOPS:
        operand = _safe_eval(node.operand)
        return float(_ALLOWED_UNARYOPS[type(node.op)](operand))

    if isinstance(node, ast.Name) and node.id in _ALLOWED_NAMES:
        return float(_ALLOWED_NAMES[node.id])

    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _ALLOWED_NAMES:
        func = _ALLOWED_NAMES[node.func.id]
        args = [_safe_eval(a) for a in node.args]
        return float(func(*args))

    raise ValueError("Expressão inválida ou não permitida.")


@tool("calculator")
def calculator(expression: str) -> str:
    """Calcule expressões matemáticas com segurança.

    Use quando o usuário pedir contas, operações, porcentagens, potência, raiz, trigonometria etc.
    Aceita: + - * / // % ** ( ) e funções: sqrt, sin, cos, tan, log, log10, floor, ceil, fabs.
    Constantes: pi, e.
    """
    expr = expression.strip().replace(",", ".")
    try:
        tree = ast.parse(expr, mode="eval")
        result = _safe_eval(tree)
        # Formata removendo .0 se inteiro
        if abs(result - round(result)) < 1e-12:
            return str(int(round(result)))
        return str(result)
    except Exception as e:
        raise ValueError(f"Não consegui calcular '{expression}'. Motivo: {e}")

