"""
Document Model — uploaded PDFs / files for RAG
"""
import os
from django.db import models
from django.conf import settings


def user_document_path(instance, filename):
    """Upload to media/documents/<user_id>/<filename>"""
    return f"documents/{instance.user.id}/{filename}"


class Document(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='documents'
    )
    title = models.CharField(max_length=255)
    file = models.FileField(upload_to=user_document_path)
    file_size = models.BigIntegerField(null=True, blank=True)  # bytes
    page_count = models.IntegerField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    vector_store_id = models.CharField(max_length=255, blank=True)  # FAISS index key
    upload_time = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'documents'
        ordering = ['-upload_time']

    def __str__(self):
        return f"{self.title} ({self.user.username})"

    @property
    def filename(self):
        return os.path.basename(self.file.name)

    @property
    def file_size_mb(self):
        if self.file_size:
            return round(self.file_size / (1024 * 1024), 2)
        return None
