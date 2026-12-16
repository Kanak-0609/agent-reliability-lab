import os

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


class GeminiAgent:
    def __init__(self, model: str | None = None, system_prompt: str | None = None):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.system_prompt = system_prompt
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    def run(self, user_input: str) -> str:
        config = (
            types.GenerateContentConfig(system_instruction=self.system_prompt)
            if self.system_prompt
            else None
        )
        response = self.client.models.generate_content(
            model=self.model,
            contents=user_input,
            config=config,
        )
        return response.text or ""
