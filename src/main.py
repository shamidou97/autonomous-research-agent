import os
from openai import OpenAI
from src.agent import Agent
from src.tools.basic_tools import CalculatorTool
from src.tools.file_tools import WriteFileTool
from src.tools.search_tool import SearchTool
from src.tools.memory_tool import MemoryTool  # <--- New Tool

def main():
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    tools = [
        CalculatorTool(), 
        WriteFileTool(),
        SearchTool(),
        MemoryTool()
    ]
    
    agent = Agent(
        client=client, 
        tools=tools, 
        system_prompt=(
            "You are an AI with long-term memory. "
            "Always check your memory first before answering personal questions. "
            "Save important details about the user to memory immediately."
        )
    )
    
    # THE TEST:
    # 1. We tell it something personal.
    # 2. We ask it to recall it.
    print("--- TEACHING THE AGENT ---")
    agent.run("My name is Hamidou and I am building an AI Agent pipeline. Save this to your memory.")
    
    print("\n--- TESTING RECALL ---")
    agent.run("What is my name and what am I building? Check your memory.")

if __name__ == "__main__":
    main()