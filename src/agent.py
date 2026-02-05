import json
from typing import List
from openai import OpenAI
from termcolor import colored
from src.tools.base import BaseTool

class Agent:
    def __init__(self, client: OpenAI, tools: List[BaseTool], system_prompt: str = ""):
        self.client = client
        self.tools = {tool.name: tool for tool in tools}  # Dictionary for easy lookup
        self.system_prompt = system_prompt
        self.messages = []
        
        if self.system_prompt:
            self.messages.append({"role": "system", "content": self.system_prompt})

    def get_tool_schemas(self):
        """Converts our Python tools into the OpenAI JSON format."""
        return [tool.to_openai_schema() for tool in self.tools.values()]

    def run(self, user_input: str):
        """
        The Main 'ReAct' Loop.
        1. Accept User Input
        2. Think (Call LLM)
        3. Act (Execute Tool if requested)
        4. Observe (Feed result back to LLM)
        5. Repeat until final answer.
        """
        
        # 1. Add user input to memory
        self.messages.append({"role": "user", "content": user_input})

        print(colored(f"\nUser: {user_input}", "blue"))

        # Start the loop (Limit to 5 turns to prevent infinite loops)
        for turn in range(5):
            print(colored(f"Thinking (Turn {turn+1})...", "yellow"))
            
            # 2. Call the Brain
            response = self.client.chat.completions.create(
                model="gpt-4", # or gpt-3.5-turbo
                messages=self.messages,
                tools=self.get_tool_schemas(),
                tool_choice="auto" 
            )

            message = response.choices[0].message

            # 3. Check if the Brain wants to run a tool
            if message.tool_calls:
                # Append the "Thought" (Assistant's request) to history
                self.messages.append(message)
                
                # Execute each requested tool
                for tool_call in message.tool_calls:
                    function_name = tool_call.function.name
                    arguments = json.loads(tool_call.function.arguments)
                    
                    print(colored(f"  -> Action: Calling tool '{function_name}' with args {arguments}", "magenta"))
                    
                    # 4. Execute the Tool
                    if function_name in self.tools:
                        result = self.tools[function_name].run(**arguments)
                        print(colored(f"  -> Observation: {result}", "green"))
                        
                        # 5. Add the Result to Memory
                        self.messages.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "content": str(result)
                        })
                    else:
                        print(colored(f"Error: Tool {function_name} not found", "red"))
            
            else:
                # No tool call means the Agent is ready to speak the final answer
                final_response = message.content
                self.messages.append({"role": "assistant", "content": final_response})
                print(colored(f"\nAgent: {final_response}", "cyan"))
                return final_response

        return "I got stuck in a loop and couldn't solve it."