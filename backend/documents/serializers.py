from rest_framework import serializers
from .models import Document


class DocumentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Document
        fields = [
            'id',
            'owner',
            'title',
            'file',
            'extracted_pages',
            'status',
            'error_message',
            'created_at',
            'updated_at',
        ]

        read_only_fields = [
            'id',
            'owner',
            'extracted_pages',
            'status',
            'error_message',
            'created_at',
            'updated_at',
        ]

    def validate_file(self, value):
        if not value.name.lower().endswith('.pdf'):
            raise serializers.ValidationError(
                "Only PDF files are allowed."
            )

        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError(
                "File size cannot exceed 10 MB."
            )

        return value