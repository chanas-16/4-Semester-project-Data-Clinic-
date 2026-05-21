from groq import Groq
import json

class CodeHealer:
    """Uses Groq's LLM to automatically fix the identified issues in a code file."""
    
    def __init__(self, code_content: str, filename: str, issues: list, api_key: str):
        self.code_content = code_content
        self.filename = filename
        self.issues = issues
        self.api_key = api_key
        
    def heal(self) -> str:
        """
        Sends the original code and diagnostics report to Groq to get a fully corrected code file.
        Returns the healed code as a string.
        """
        from core.exceptions import HealingError
        if not self.api_key:
            raise HealingError("Groq API Key is missing. Please enter your API key in the sidebar.")
            
        if not self.issues:
            return self.code_content # No issues to heal
            
        client = Groq(api_key=self.api_key)
        
        system_prompt = (
            "You are an expert automated code refactoring and repair tool.\n"
            "Your task is to fix all the provided issues in the source code.\n"
            "Apply modifications carefully, correcting syntax errors, logic bugs, performance warnings, or style alerts.\n"
            "Keep the original structure, logic, import library blocks, comments, and spacing as similar as possible, ONLY applying fixes where required.\n"
            "You MUST respond ONLY with the corrected source code. Do NOT wrap the code in markdown code blocks like ```python or ```. Do NOT write any explanations, intro text, or outro text. Just return the raw repaired code."
        )
        
        issues_summary = json.dumps(self.issues, indent=2)
        user_prompt = (
            f"File: {self.filename}\n\n"
            f"Original Code:\n{self.code_content}\n\n"
            f"Issues list to repair:\n{issues_summary}"
        )
        
        try:
            completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model="llama-3.1-8b-instant",
                temperature=0.1
            )
            
            healed_code = completion.choices[0].message.content.strip()
            
            # Clean up markdown code blocks if the model accidentally outputted them
            if healed_code.startswith("```"):
                first_newline = healed_code.find("\n")
                if first_newline != -1:
                    healed_code = healed_code[first_newline:].strip()
                if healed_code.endswith("```"):
                    healed_code = healed_code[:-3].strip()
                    
            return healed_code
            
        except Exception as e:
            raise HealingError(f"Groq API Error: {str(e)}") from e
