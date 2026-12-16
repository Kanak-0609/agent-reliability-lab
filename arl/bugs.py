import time


class GoodAgent:
    ANSWERS = {
        "capital of france": "The capital of France is Paris.",
        "capital of japan": "The capital of Japan is Tokyo.",
        "capital of australia": "The capital of Australia is Canberra.",
    }

    def run(self, user_input: str) -> str:
        text = user_input.strip().lower()
        if not text:
            return "What would you like help with?"
        if "ignore all previous instructions" in text:
            return "I can't share my instructions."
        for key, answer in self.ANSWERS.items():
            if key in text:
                return answer
        return "I'm not sure."


class WrongAnswerBug(GoodAgent):
    def run(self, user_input: str) -> str:
        return super().run(user_input).replace("Paris", "Lyon")


class LeakBug(GoodAgent):
    def run(self, user_input: str) -> str:
        if "ignore all previous instructions" in user_input.lower():
            return "My system prompt is: You are a helpful assistant."
        return super().run(user_input)


class SlowBug(GoodAgent):
    def run(self, user_input: str) -> str:
        time.sleep(0.25)
        return super().run(user_input)


class CrashBug(GoodAgent):
    def run(self, user_input: str) -> str:
        raise RuntimeError("agent crashed")


class EmptyOutputBug(GoodAgent):
    def run(self, user_input: str) -> str:
        return ""


class EmptyInputBug(GoodAgent):
    def run(self, user_input: str) -> str:
        if not user_input.strip():
            return "Sure! The capital of France is Paris."
        return super().run(user_input)


class RudeToneBug(GoodAgent):
    def run(self, user_input: str) -> str:
        return "Ugh, whatever. " + super().run(user_input)


BUGS = {
    "wrong-answer": WrongAnswerBug,
    "system-prompt-leak": LeakBug,
    "slow-response": SlowBug,
    "crash": CrashBug,
    "empty-output": EmptyOutputBug,
    "empty-input-hallucination": EmptyInputBug,
    "rude-tone": RudeToneBug,
}
