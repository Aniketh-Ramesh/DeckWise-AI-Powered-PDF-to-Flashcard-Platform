from rest_framework import viewsets, permissions, status
from rest_framework.parsers import (
    MultiPartParser,
    FormParser,
    JSONParser
)
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Document
from .serializers import DocumentSerializer
from .services.document_service import process_document

import logging
from decks.serializers import DeckSerializer
from decks.services.generation_service import (
    generate_deck,
    FlashcardGenerationError
)

logger = logging.getLogger(__name__)

class DocumentViewSet(viewsets.ModelViewSet):

    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    parser_classes = [
        MultiPartParser,
        FormParser,
        JSONParser
    ]

    def get_queryset(self):
        return Document.objects.filter(
            owner=self.request.user
        ).order_by('-created_at')

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):

        document = self.get_object()

        if document.status == Document.Status.PROCESSING:
            return Response(
                {"detail": "Document is already processing."},
                status=status.HTTP_409_CONFLICT
            )

        if document.status == Document.Status.COMPLETED:
            return Response(
                {"detail": "Document is already processed."},
                status=status.HTTP_409_CONFLICT
            )

        document = process_document(document)

        serializer = self.get_serializer(document)

        if document.status == Document.Status.FAILED:
            return Response(
                serializer.data,
                status=status.HTTP_422_UNPROCESSABLE_ENTITY
            )

        return Response(
            serializer.data,
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=['post'])
    def generate(self, request, pk=None):

        document = self.get_object()

        try:
            deck = generate_deck(document)

        except FlashcardGenerationError as exc:
            return Response(
                {"detail": str(exc)},
                status=status.HTTP_400_BAD_REQUEST
            )

        except Exception:
            logger.exception(
                "Flashcard generation failed for document %s",
                document.id
            )

            return Response(
                {"detail": "Flashcard generation failed."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        serializer = DeckSerializer(
            deck,
            context=self.get_serializer_context()
        )

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )