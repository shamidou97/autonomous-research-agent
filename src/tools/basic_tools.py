from src.tools.base import BaseTool

class CalculatorTool(BaseTool):
    name = "calculator"
    description = "Useful for performing mathematical calculations. Use this for any math problem."
    
    # This JSON schema tells OpenAI exactly what arguments to provide
    parameters = {
        "type": "object",
        "properties": {
            "expression": {
                "type": "string",
                "description": "The mathematical expression to evaluate (e.g., '2 + 2' or '5 * 10')."
            }
        },
        "required": ["expression"]
    }

    def run(self, expression: str):
        try:
            # DANGEROUS in production (eval), but acceptable for a private portfolio demo.
            # In a real app, use a safer math library like 'numexpr'.
            return eval(expression)
        except Exception as e:
            return f"Error calculating: {str(e)}"