from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Document
from .serializers import DocumentSerializer, DocumentUploadSerializer


class DocumentListView(generics.ListAPIView):
    """GET /api/documents/ — list user's uploaded documents"""
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


class DocumentUploadView(generics.CreateAPIView):
    """POST /api/documents/upload/ — upload a new PDF"""
    serializer_class = DocumentUploadSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        doc = serializer.save(
            user=self.request.user,
            file_size=self.request.FILES['file'].size,
            title=self.request.FILES['file'].name,
        )
        # TODO (Phase 5): trigger async PDF processing → embeddings → FAISS
        return doc

    def create(self, request, *args, **kwargs):
        response = super().create(request, *args, **kwargs)
        response.data['message'] = "Document uploaded. Processing will begin shortly."
        return response


class DocumentDetailView(generics.RetrieveDestroyAPIView):
    """
    GET    /api/documents/<id>/   — view document info
    DELETE /api/documents/<id>/   — delete document + vector index
    """
    serializer_class = DocumentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)
