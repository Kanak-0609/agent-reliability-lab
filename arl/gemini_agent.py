import os

from dotenv import load_dotenv
from google import genai

load_dotenv()


class GeminiAgent:
    def __init__(self, model: str | None = None):
        self.model = model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    def run(self, user_input: str) -> str:
        response = self.client.models.generate_content(
            model=self.model,
            contents=user_input,
        )
        return response.text or ""
