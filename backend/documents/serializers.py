from rest_framework import serializers
from .models import Document


class DocumentUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Document
        fields = ['id', 'title', 'file', 'upload_time']

    def validate_file(self, value):
        # Max 20MB
        max_size = 20 * 1024 * 1024
        if value.size > max_size:
            raise serializers.ValidationError("File size must be under 20MB.")
        # Only PDFs for now
        if not value.name.lower().endswith('.pdf'):
            raise serializers.ValidationError("Only PDF files are supported.")
        return value


class DocumentSerializer(serializers.ModelSerializer):
    filename = serializers.ReadOnlyField()
    file_size_mb = serializers.ReadOnlyField()

    class Meta:
        model = Document
        fields = ['id', 'title', 'filename', 'file_size_mb', 'page_count',
                  'status', 'error_message', 'upload_time']
        read_only_fields = ['id', 'status', 'page_count', 'error_message', 'upload_time']
