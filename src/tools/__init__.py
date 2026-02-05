from abc import ABC, abstractmethod
from typing import Any

class BaseTool(ABC):
    """
    The Abstract Base Class (Interface) that all Tools must inherit from.
    This ensures our Agent knows exactly how to interact with any tool we add.
    """
    
    @property
    @abstractmethod
    def name(self) -> str:
        """The name the LLM uses to call this tool (e.g., 'calculator')."""
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        """A clear description of what the tool does and its arguments."""
        pass

    @abstractmethod
    def run(self, **kwargs: Any) -> Any:
        """The actual code to execute (e.g., running the math or API call)."""
        pass

    def to_openai_schema(self) -> dict:
        """
        Automatically converts the tool into the JSON schema OpenAI expects.
        This allows the 'Brain' to see the tool's signature.
        """
        # Note: In a production system, we would auto-generate the parameters JSON 
        # from the function signature. For this portfolio project, we will 
        # hard-code the schema in the concrete tool for clarity.
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                # We will expect the child class to define 'parameters' 
                # if it needs strict schema validation.
                "parameters": getattr(self, "parameters", {"type": "object", "properties": {}})
            }
        }