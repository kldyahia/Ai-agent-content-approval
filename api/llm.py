import os

from dotenv import load_dotenv
from langchain_groq import ChatGroq

from src.schemas import Content, CriticResult

load_dotenv()


def create_llms():
    api_key = os.getenv("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError(
            "GROQ_API_KEY is not configured."
        )

    model = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b",
    )

    # -------------------------
    # Drafter
    # -------------------------
    drafter_llm = ChatGroq(
        model=model,
        api_key=api_key,
        temperature=0.2,
    ).with_structured_output(Content)

    # -------------------------
    # Critic
    # -------------------------
    critic_base = ChatGroq(
        model=model,
        api_key=api_key,
        temperature=0.0,
    )

    critic_llm = critic_base.with_structured_output(
        CriticResult,
        method="json_mode",
    )

    # -------------------------
    # Reviser
    # -------------------------
    reviser_llm = ChatGroq(
        model=model,
        api_key=api_key,
        temperature=0.2,
    ).with_structured_output(Content)

    return (
        drafter_llm,
        critic_llm,
        reviser_llm,
    )


if __name__ == "__main__":
    drafter, critic, reviser = create_llms()

    result = critic.invoke(
        """
        Evaluate this content:

        Hello, this is a test post.

        Return ONLY JSON with:
        - passed
        - violations
        """
    )

    print(result)