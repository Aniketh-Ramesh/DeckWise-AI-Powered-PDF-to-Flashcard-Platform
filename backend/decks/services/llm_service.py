from google import genai
from django.conf import settings
from google.genai import types
from .validation_service import FlashcardResponse
def get_gemini_client():

    if not settings.GEMINI_API_KEY:
        raise ValueError("Gemini API key is missing.")

    return genai.Client(
        api_key=settings.GEMINI_API_KEY
    )
def generate_flashcards(prompt):

    with get_gemini_client() as client:

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=FlashcardResponse
            )
        )

        if not response.text:
            raise ValueError(
                "Gemini returned an empty response."
            )

        result = FlashcardResponse.model_validate_json(
            response.text
        )

        return result.flashcards
def generate_text(prompt):

    with get_gemini_client() as client:

        response = client.models.generate_content(
            model=settings.GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise ValueError("Gemini returned an empty response.")

        return response.text