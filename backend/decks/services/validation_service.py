from pydantic import BaseModel, Field


class GeneratedFlashcard(BaseModel):

    question: str = Field(min_length=1)

    answer: str = Field(min_length=1)

    source_page: int = Field(ge=1)


class FlashcardResponse(BaseModel):

    flashcards: list[GeneratedFlashcard]

def validate_flashcards(cards, chunk, seen_questions):

    valid_pages = {
        page["page"] for page in chunk
    }

    validated_cards = []

    for card in cards:

        question = card.question.strip()
        answer = card.answer.strip()

        if not question or not answer:
            continue

        if card.source_page not in valid_pages:
            continue

        normalized_question = " ".join(
            question.casefold().split()
        )

        if normalized_question in seen_questions:
            continue

        seen_questions.add(normalized_question)

        validated_cards.append({
            "question": question,
            "answer": answer,
            "source_page": card.source_page
        })

    return validated_cards