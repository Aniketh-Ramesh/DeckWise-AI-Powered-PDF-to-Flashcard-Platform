from rest_framework import serializers
from documents.models import Document
from .models import Deck, Flashcard


class DeckSerializer(serializers.ModelSerializer):

    class Meta:
        model = Deck
        fields = [
            'id',
            'document',
            'title',
            'description',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id', 'created_at', 'updated_at'
        ]

    def validate_document(self, value):
        if value.owner != self.context['request'].user:
            raise serializers.ValidationError(
                "You do not own this document."
            )

        if self.instance and value != self.instance.document:
            raise serializers.ValidationError(
                "Cannot change the source document."
            )

        return value


class FlashcardSerializer(serializers.ModelSerializer):

    class Meta:
        model = Flashcard
        fields = [
            'id',
            'deck',
            'question',
            'answer',
            'source_page',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id', 'created_at', 'updated_at'
        ]

    def validate_deck(self, value):
        if value.document.owner != self.context['request'].user:
            raise serializers.ValidationError(
                "You do not own this deck."
            )

        if self.instance and value != self.instance.deck:
            raise serializers.ValidationError(
                "Cannot change the parent deck."
            )

        return value

    def validate_source_page(self, value):
        if value < 1:
            raise serializers.ValidationError(
                "Page number must be at least 1."
            )

        return value