import os
import streamlit as st

from agents.hiring_manager import HiringManagerAgent
from agents.company_values import CompanyValuesAgent
AGENTS = {
    "Hiring Manager": HiringManagerAgent(),
    "Company Values": CompanyValuesAgent(),
}

AVAILABLE_INTERVIEWERS = list(AGENTS.keys())

DEFAULT_JOB_DESCRIPTION = """Senior Software Engineer at a fast-growing SaaS company building a real-time analytics platform. The role requires building scalable backend services, owning features end-to-end, and collaborating with product and design teams."""

DEFAULT_RESUME = """Senior Software Engineer with 5 years of experience building distributed systems. Led a team of 3 to migrate a monolith to microservices. Reduced p99 latency by 40%. Built real-time dashboards handling 1M+ events/day."""

DEFAULT_VALUES = """- Customer Obsession: Start with the customer and work backwards.
- Think Big: Dream big, but deliver iteratively.
- Hire and Develop the Best: Raise the bar with every hire.
- Insist on the Highest Standards: Never accept less than excellence.
- Deliver Results: Focus on key inputs and deliver them with quality.
- Have Backbone: Disagree and commit when you disagree."""

DEFAULT_HIRING_MANAGER_GUIDANCE = """Look for candidates who take ownership of ambiguous problems and deliver measurable impact. Prefer candidates who can articulate trade-offs clearly. Value shipping over perfection."""

DEFAULT_PREP_NOTES = """Be specific with metrics and outcomes. Use the STAR method (Situation, Task, Action, Result). Prepare stories about conflicts and how you resolved them."""


def _build_context() -> dict:
    return {
        "job_description": st.session_state.get("job_description", ""),
        "resume": st.session_state.get("resume", ""),
        "company_values": st.session_state.get("company_values", ""),
        "hiring_manager_guidance": st.session_state.get("hiring_manager_guidance", ""),
        "general_prep_notes": st.session_state.get("general_prep_notes", ""),
        "api_base_url": st.session_state.get("api_base_url"),
        "api_key": st.session_state.get("api_key") or None,
        "api_model": st.session_state.get("api_model"),
    }


def _get_agent() -> HiringManagerAgent:
    name = st.session_state.get("interviewer", AVAILABLE_INTERVIEWERS[0])
    return AGENTS[name]


def _generate_question():
    context = _build_context()
    agent = _get_agent()
    with st.spinner("Generating question..."):
        result = agent.generate_question(context)
    st.session_state.current_question = result.question
    st.session_state.evaluation = None


def _evaluate_answer():
    context = _build_context()
    agent = _get_agent()
    question = st.session_state.get("current_question", "")
    answer = st.session_state.get("candidate_answer", "")
    if not answer.strip():
        st.warning("Please write an answer before evaluating.")
        return
    with st.spinner("Evaluating your answer..."):
        result = agent.evaluate_answer(context, question, answer)
    st.session_state.evaluation = result


def main():
    st.set_page_config(page_title="Multi-Agent Interview Panel Simulator", layout="wide")
    st.title("Multi-Agent Interview Panel Simulator")
    st.caption("Practice interviews with specialized AI agents that simulate real interviewers.")

    with st.sidebar:
        st.header("Configuration")

        st.selectbox(
            "Select Interviewer",
            options=AVAILABLE_INTERVIEWERS,
            key="interviewer",
        )

        st.divider()
        st.subheader("LLM Provider")

        st.text_input(
            "API Base URL",
            value=os.environ.get("OPENAI_BASE_URL", "http://localhost:11434/v1"),
            key="api_base_url",
            help="Ollama: http://localhost:11434/v1 | OpenAI: https://api.openai.com/v1 | Groq: https://api.groq.com/openai/v1",
        )
        st.text_input(
            "API Key",
            value=os.environ.get("OPENAI_API_KEY", ""),
            key="api_key",
            type="password",
            help="Leave blank for Ollama (local). Required for OpenAI / Groq.",
        )
        st.text_input(
            "Model Name",
            value=os.environ.get("OPENAI_MODEL", "llama3.2:3b"),
            key="api_model",
            help="Ollama: llama3.2:3b | OpenAI: gpt-4o-mini | Groq: llama-3.1-8b-instant",
        )

        st.divider()
        st.subheader("Shared Context")

        st.text_area(
            "Job Description",
            value=DEFAULT_JOB_DESCRIPTION,
            height=150,
            key="job_description",
        )
        st.text_area("Resume", value=DEFAULT_RESUME, height=150, key="resume")
        st.text_area(
            "Company Values / Leadership Principles",
            value=DEFAULT_VALUES,
            height=150,
            key="company_values",
        )
        st.text_area(
            "Hiring Manager Interview Guidance",
            value=DEFAULT_HIRING_MANAGER_GUIDANCE,
            height=100,
            key="hiring_manager_guidance",
        )
        st.text_area(
            "General Interview Prep Notes",
            value=DEFAULT_PREP_NOTES,
            height=100,
            key="general_prep_notes",
        )

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("Step 1 — Generate Question")
        st.button("Generate Interview Question", on_click=_generate_question, type="primary")

        if st.session_state.get("current_question"):
            st.markdown("**Question:**")
            st.info(st.session_state.current_question)

    with col2:
        st.subheader("Step 2 — Answer & Evaluate")
        st.text_area("Your Answer", height=200, key="candidate_answer")
        st.button("Evaluate My Answer", on_click=_evaluate_answer, type="primary")

    st.divider()

    if st.session_state.get("evaluation"):
        eval_result = st.session_state.evaluation

        score = eval_result.score
        score_colors = {
            "Strong Pass": "🟢",
            "Pass": "🟡",
            "Borderline": "🟠",
            "Weak": "🔴",
            "Not Passed": "⛔",
        }
        st.subheader(f"Evaluation: {score_colors.get(score, '')} {score}")

        col_a, col_b = st.columns(2)

        with col_a:
            st.markdown("**Strengths**")
            for s in eval_result.strengths:
                st.markdown(f"- {s}")

            st.markdown("**Suggestions**")
            for s in eval_result.suggestions:
                st.markdown(f"- {s}")

        with col_b:
            st.markdown("**Weaknesses**")
            for w in eval_result.weaknesses:
                st.markdown(f"- {w}")

            st.markdown("**Follow-up Question**")
            st.info(eval_result.follow_up_question)


if __name__ == "__main__":
    main()
