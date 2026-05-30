from typing import Dict, Any
from agents.base_agent import InterviewAgent
from models.schemas import QuestionOutput, EvaluationOutput
from utils.llm import structured_completion


SYSTEM_PROMPT_PATH = "prompts/hiring_manager_prompt.txt"


class HiringManagerAgent(InterviewAgent):
    """Generates execution-focused behavioral questions and evaluates answers."""

    def __init__(self):
        with open(SYSTEM_PROMPT_PATH, encoding="utf-8") as f:
            system_prompt = f.read()
        super().__init__(system_prompt)

    def _format_context(self, context: Dict[str, Any]) -> str:
        return self.system_prompt.format(
            job_description=context.get("job_description", "N/A"),
            resume=context.get("resume", "N/A"),
            hiring_manager_guidance=context.get("hiring_manager_guidance", "N/A"),
            general_prep_notes=context.get("general_prep_notes", "N/A"),
        )

    def _llm_config(self, context: Dict[str, Any]) -> dict:
        return {
            "base_url": context.get("api_base_url"),
            "api_key": context.get("api_key"),
            "model": context.get("api_model"),
        }

    def generate_question(self, context: Dict[str, Any]) -> QuestionOutput:
        prompt = self._format_context(context)
        user_msg = "Generate one behavioral interview question and explain what it evaluates."
        return structured_completion(
            system_prompt=prompt,
            user_prompt=user_msg,
            response_model=QuestionOutput,
            temperature=0.7,
            **self._llm_config(context),
        )

    def evaluate_answer(self, context: Dict[str, Any], question: str, answer: str) -> EvaluationOutput:
        prompt = self._format_context(context)
        evaluation_prompt = f"""
QUESTION:
{question}

CANDIDATE ANSWER:
{answer}

Evaluate this answer against the Hiring Manager criteria. Be rigorous but fair.
Provide a score, strengths, weaknesses, specific suggestions, and a follow-up question.
"""
        return structured_completion(
            system_prompt=prompt,
            user_prompt=evaluation_prompt,
            response_model=EvaluationOutput,
            temperature=0.2,
            **self._llm_config(context),
        )
