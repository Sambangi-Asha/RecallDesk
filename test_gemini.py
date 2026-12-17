"""Live check when run directly. Calls Gemini."""


def main():
    import os
    from dotenv import load_dotenv
    from google import genai

    load_dotenv()

    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL")

    if not api_key or not model:
        raise ValueError("Missing Gemini configuration")

    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model=model,
            contents="Introduce yourself as RecallDesk, an AI customer support assistant, in one sentence."
        )

        print("Gemini connection successful!")
        print(response.text)

    finally:
        client.close()


if __name__ == "__main__":
    main()
