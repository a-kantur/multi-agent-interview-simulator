from abc import ABC, abstractmethod
from typing import Dict, Any
from models.schemas import QuestionOutput, EvaluationOutput


class InterviewAgent(ABC):
    """Base class for all interview agents."""

    def __init__(self, system_prompt: str):
        self.system_prompt = system_prompt

    @abstractmethod
    def generate_question(self, context: Dict[str, Any]) -> QuestionOutput:
        ...

    @abstractmethod
    def evaluate_answer(self, context: Dict[str, Any], question: str, answer: str) -> EvaluationOutput:
        ...
