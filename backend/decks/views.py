from rest_framework import viewsets, permissions
from .models import Deck, Flashcard
from .serializers import DeckSerializer, FlashcardSerializer


class DeckViewSet(viewsets.ModelViewSet):

    serializer_class = DeckSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Deck.objects.filter(
            document__owner=self.request.user
        ).order_by('-created_at')


class FlashcardViewSet(viewsets.ModelViewSet):

    serializer_class = FlashcardSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        queryset = Flashcard.objects.filter(
            deck__document__owner=self.request.user
        )

        deck_id = self.request.query_params.get('deck')

        if deck_id is not None:
            if not deck_id.isdigit():
                from rest_framework.exceptions import ValidationError
                raise ValidationError(
                    {"deck": "Invalid deck ID."}
                )

            queryset = queryset.filter(deck_id=deck_id)

        return queryset.order_by('id')