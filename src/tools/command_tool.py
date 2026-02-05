import subprocess
from src.tools.base import BaseTool

class RunCommandTool(BaseTool):
    name = "run_command"
    description = "Executes a shell command in the terminal. Useful for running Python scripts or listing files."
    
    parameters = {
        "type": "object",
        "properties": {
            "command": {
                "type": "string",
                "description": "The command to run (e.g., 'python workspace/fib.py' or 'ls workspace')."
            }
        },
        "required": ["command"]
    }

    def run(self, command: str):
        try:
            # Security: Basic check to prevent dangerous commands
            forbidden = ["rm", "sudo", "mv", "chmod"]
            if any(cmd in command for cmd in forbidden):
                return "Error: Command not allowed for safety reasons."

            # Execute the command
            result = subprocess.run(
                command, 
                shell=True, 
                capture_output=True, 
                text=True,
                timeout=10 # Prevent hanging forever
            )
            
            # Return standard output or error
            if result.returncode == 0:
                return result.stdout.strip() if result.stdout else "Command executed successfully (no output)."
            else:
                return f"Error: {result.stderr.strip()}"
                
        except Exception as e:
            return f"Execution failed: {str(e)}"