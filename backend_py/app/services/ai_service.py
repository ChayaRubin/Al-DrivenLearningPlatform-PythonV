from openai import OpenAI

from app.core.config import get_settings


settings = get_settings()
client = OpenAI(api_key=settings.jwt_secret_key)  # placeholder, will override below


def get_client() -> OpenAI:
    # Recreate per-call with correct key from env (OPENAI_API_KEY)
    from os import getenv

    api_key = getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured")
    return OpenAI(api_key=api_key)


async def generate_lesson(category_name: str, subcategory_name: str, user_prompt: str) -> str:
    client = get_client()
    completion = await client.chat.completions.create(
        model=getenv("OPENAI_CHAT_MODEL", "gpt-4o-mini"),
        messages=[
            {
                "role": "system",
                "content": (
                    'You are a helpful teacher. Create a clear, structured lesson based on the user\'s '
                    f'learning request. Use the category "{category_name}" and sub-category "{subcategory_name}" '
                    "as context. Format the lesson with short paragraphs and optional bullet points. "
                    "Do not use markdown headers."
                ),
            },
            {"role": "user", "content": user_prompt},
        ],
        max_tokens=1000,
    )
    text = completion.choices[0].message.content.strip() if completion.choices else ""
    if not text:
        raise RuntimeError("Empty response from AI")
    return text

