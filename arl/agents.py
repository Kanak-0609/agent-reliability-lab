from typing import Protocol


class Agent(Protocol):
    def run(self, user_input: str) -> str: ...


class EchoAgent:
    """Fake agent for testing the pipeline. Answers one question, echoes the rest."""

    def run(self, user_input: str) -> str:
        if "capital of france" in user_input.lower():
            return "The capital of France is Paris."
        return f"You said: {user_input}"
