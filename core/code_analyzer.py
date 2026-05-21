import os
from groq import Groq
import json

class CodeAnalyzer:
    """Uses Groq's LLM to analyze code files for syntax, logical, and style errors."""
    
    def __init__(self, code_content: str, filename: str, api_key: str):
        self.code_content = code_content
        self.filename = filename
        self.api_key = api_key
        
    def get_language(self) -> str:
        ext = os.path.splitext(self.filename)[1].lower()
        lang_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.html': 'HTML',
            '.css': 'CSS',
            '.cpp': 'C++',
            '.c': 'C',
            '.h': 'C Header',
            '.java': 'Java',
            '.cs': 'C#',
            '.go': 'Go',
            '.rs': 'Rust',
            '.php': 'PHP',
            '.sh': 'Shell Script',
            '.sql': 'SQL'
        }
        return lang_map.get(ext, 'Plain Text')

    def run_diagnostics(self) -> dict:
        """
        Sends the code to Groq to retrieve a structured list of issues.
        Returns a dict conforming to code analysis schema.
        """
        from core.exceptions import AnalysisError
        if not self.api_key:
            raise AnalysisError("Groq API Key is missing. Please enter your API key in the sidebar.")

        language = self.get_language()
        total_lines = len(self.code_content.splitlines())

        client = Groq(api_key=self.api_key)
        
        system_prompt = (
            "You are an expert static analysis and code review tool. "
            "Analyze the provided source code for syntax errors, logical bugs, "
            "performance bottlenecks, and security vulnerabilities.\n"
            "You MUST respond ONLY with a JSON object conforming exactly to this schema:\n"
            "{\n"
            "    \"total_lines\": <integer>,\n"
            "    \"language\": \"<string>\",\n"
            "    \"health_score\": <integer from 0 to 100 where 100 is perfectly clean code and 0 is completely broken code>,\n"
            "    \"issues_count\": <integer>,\n"
            "    \"issues\": [\n"
            "        {\n"
            "            \"line\": <integer or null>,\n"
            "            \"type\": \"Syntax\" | \"Logic\" | \"Performance\" | \"Security\" | \"Style\",\n"
            "            \"description\": \"<string description of the issue>\",\n"
            "            \"severity\": \"Critical\" | \"Warning\" | \"Info\",\n"
            "            \"suggested_fix\": \"<string code block or explanation showing how to fix this issue>\"\n"
            "        }\n"
            "    ]\n"
            "}"
        )
        
        user_prompt = f"File: {self.filename}\nLanguage: {language}\n\nCode Content:\n{self.code_content}"

        try:
            # We use Llama3 8b or 70b. llama3-8b-8192 is fast and fully supports JSON mode.
            completion = client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                model="llama-3.1-8b-instant",
                response_format={"type": "json_object"},
                temperature=0.1
            )
            
            result_json = completion.choices[0].message.content
            issues = json.loads(result_json)
            
            # Sanity-check and fill required fields
            issues.setdefault("total_lines", total_lines)
            issues.setdefault("language", language)
            issues.setdefault("health_score", 100)
            issues.setdefault("issues_count", len(issues.get("issues", [])))
            
            return issues
            
        except Exception as e:
            raise AnalysisError(f"Groq API Error: {str(e)}") from e
