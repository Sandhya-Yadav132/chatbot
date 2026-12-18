import os
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)


def generate_response(prompt : str):

    response = client.models.generate_content(
        model = "gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text