"""
Chat Models: ChatSession and Message
"""
from django.db import models
from django.conf import settings


class ChatSession(models.Model):
    """
    A conversation thread between a user and the AI.
    Each session has its own isolated message history.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='chat_sessions'
    )
    title = models.CharField(max_length=255, blank=True, default='New Chat')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'chat_sessions'
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} — {self.title}"

    def get_recent_messages(self, limit=10):
        """Returns last N messages for passing to LLM as context."""
        return self.messages.order_by('-timestamp')[:limit][::-1]


class Message(models.Model):
    """
    A single message in a chat session.
    role: 'user' or 'assistant'
    """
    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]

    session = models.ForeignKey(
        ChatSession,
        on_delete=models.CASCADE,
        related_name='messages'
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    tokens_used = models.IntegerField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'messages'
        ordering = ['timestamp']

    def __str__(self):
        return f"[{self.role}] {self.content[:60]}..."
