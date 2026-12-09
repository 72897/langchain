"""A calculator the model can use, so that sums are worked out and not guessed."""
import numexpr
from langchain_core.tools import tool


@tool
def calculator(expression: str) -> str:
    """Work out a numeric expression such as "37593 * 67" or "(5 + 7) / 2" or "sqrt(144)"."""
    try:
        return str(numexpr.evaluate(expression.replace("^", "**"), local_dict={}, global_dict={}).item())
    except Exception as e:
        return f"Could not calculate {expression!r}: {e}"
