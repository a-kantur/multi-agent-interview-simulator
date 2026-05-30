from pydantic import BaseModel, Field
from typing import List, Literal


ScoreValue = Literal["Strong Pass", "Pass", "Borderline", "Weak", "Not Passed"]


class QuestionOutput(BaseModel):
    question: str = Field(description="The interview question")
    evaluation_focus: str = Field(description="What skills or traits this question evaluates")


class EvaluationOutput(BaseModel):
    score: ScoreValue = Field(description="Overall score for the answer")
    strengths: List[str] = Field(description="List of strengths in the answer")
    weaknesses: List[str] = Field(description="List of weaknesses or gaps")
    suggestions: List[str] = Field(description="Actionable suggestions for improvement")
    follow_up_question: str = Field(description="A follow-up question to probe deeper")
