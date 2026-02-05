import os
from src.tools.base import BaseTool

class WriteFileTool(BaseTool):
    name = "write_file"
    description = "Useful for writing code, notes, or data to a file. Overwrites existing files."
    
    parameters = {
        "type": "object",
        "properties": {
            "filename": {
                "type": "string",
                "description": "The name of the file (e.g., 'fibonacci.py' or 'notes.txt')."
            },
            "content": {
                "type": "string",
                "description": "The text content to write into the file."
            }
        },
        "required": ["filename", "content"]
    }

    def run(self, filename: str, content: str):
        try:
            # Security: Force files to be written to a 'workspace' folder
            # to prevent the agent from overwriting its own brain!
            workspace = "workspace"
            if not os.path.exists(workspace):
                os.makedirs(workspace)
                
            filepath = os.path.join(workspace, filename)
            
            with open(filepath, 'w') as f:
                f.write(content)
                
            return f"Successfully wrote to {filepath}"
        except Exception as e:
            return f"Error writing file: {str(e)}"