from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'user', 'status', 'file_size_mb', 'page_count', 'upload_time']
    list_filter = ['status', 'upload_time']
    search_fields = ['title', 'user__username']
