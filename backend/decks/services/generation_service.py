from django.db import transaction

from documents.models import Document
from decks.models import Deck, Flashcard

from .chunking_services import create_chunks
from .prompting_service import build_flashcard_prompt
from .llm_service import generate_flashcards
from .validation_service import validate_flashcards


class FlashcardGenerationError(Exception):
    pass


def generate_deck(document, cards_per_chunk=5):

    if document.status != Document.Status.COMPLETED:
        raise FlashcardGenerationError(
            "Document must be processed first."
        )

    chunks = create_chunks(document.extracted_pages)

    if not chunks:
        raise FlashcardGenerationError(
            "No document content available."
        )

    all_cards = []
    seen_questions = set()

    for chunk in chunks:

        prompt = build_flashcard_prompt(
            chunk,
            num_cards=cards_per_chunk
        )

        generated_cards = generate_flashcards(prompt)

        valid_cards = validate_flashcards(
            generated_cards[:cards_per_chunk],
            chunk,
            seen_questions
        )

        all_cards.extend(valid_cards)

    if not all_cards:
        raise FlashcardGenerationError(
            "No valid flashcards were generated."
        )

    with transaction.atomic():

        deck = Deck.objects.create(
            document=document,
            title=f"{document.title[:240]} - Flashcards",
            description="AI-generated flashcards"
        )

        Flashcard.objects.bulk_create([
            Flashcard(
                deck=deck,
                question=card["question"],
                answer=card["answer"],
                source_page=card["source_page"]
            )
            for card in all_cards
        ])

    return deck