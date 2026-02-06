import os
import sys
import argparse
from openai import OpenAI
from src.agent import Agent
# Keeping your specific tool imports
from src.tools.basic_tools import CalculatorTool
from src.tools.file_tools import WriteFileTool
from src.tools.search_tool import SearchTool
from src.tools.memory_tool import MemoryTool

def main():
    # 1. Parse Command Line Arguments
    parser = argparse.ArgumentParser(description='AI Agent Runner')
    parser.add_argument('prompt', nargs='*', help='The task for the agent to perform')
    parser.add_argument('--task-folder', help='Isolate work in a specific sub-folder inside workspace', default=None)
    
    args = parser.parse_args()

    # 2. --- SAFETY SANDBOX CONFIGURATION ---
    # Define the safe root (Matches your Docker volume mapping)
    safe_root = "/app/workspace"
    
    # Determine the specific work directory
    if args.task_folder:
        work_dir = os.path.join(safe_root, args.task_folder)
    else:
        # If no folder specified, work in the root of workspace
        work_dir = safe_root

    # Create the directory if it doesn't exist
    os.makedirs(work_dir, exist_ok=True)
    
    # FORCE the agent to move into this directory
    print(f"--- MOVING AGENT TO SANDBOX: {work_dir} ---")
    os.chdir(work_dir)
    # ------------------------------------

    # 3. Initialize the Agent (Using your custom config)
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
    
    # 4. Run the Task
    if args.prompt:
        # If user typed a command, run that specific task
        user_prompt = " ".join(args.prompt)
        print(f"--- EXECUTING TASK: {user_prompt} ---")
        agent.run(user_prompt)
    else:
        # Default Demo (Runs only if you provide NO arguments)
        print("--- TEACHING THE AGENT (DEMO MODE) ---")
        agent.run("My name is Hamidou and I am building an AI Agent pipeline. Save this to your memory.")
        
        print("\n--- TESTING RECALL ---")
        agent.run("What is my name and what am I building? Check your memory.")

if __name__ == "__main__":
    main()