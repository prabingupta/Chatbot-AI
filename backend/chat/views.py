"""
Chat Views
- List / create / delete chat sessions
- Send a message and get an AI response
"""
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import ChatSession, Message
from .serializers import (
    ChatSessionSerializer,
    ChatSessionListSerializer,
    MessageSerializer,
    SendMessageSerializer,
)
from ai_engine.engine import get_ai_response


class ChatSessionListCreateView(generics.ListCreateAPIView):
    """
    GET  /api/chat/sessions/      — list all sessions for logged-in user
    POST /api/chat/sessions/      — create a new session
    """
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        if self.request.method == 'GET':
            return ChatSessionListSerializer
        return ChatSessionSerializer

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ChatSessionDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    GET    /api/chat/sessions/<id>/   — get session with all messages
    PATCH  /api/chat/sessions/<id>/   — rename session
    DELETE /api/chat/sessions/<id>/   — delete session and all messages
    """
    serializer_class = ChatSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return ChatSession.objects.filter(user=self.request.user)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def send_message(request):
    """
    POST /api/chat/send/

    Body:
    {
        "message": "Hello, who are you?",
        "session_id": 3,          ← optional; creates new session if omitted
        "language": "en"          ← optional, default "en"
    }

    Response:
    {
        "session_id": 3,
        "user_message": { ... },
        "ai_message": { ... }
    }
    """
    serializer = SendMessageSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)

    user = request.user
    user_text = serializer.validated_data['message']
    session_id = serializer.validated_data.get('session_id')
    language = serializer.validated_data.get('language', 'en')

    # ── Get or create session ───────────────────────────────────────────────
    if session_id:
        try:
            session = ChatSession.objects.get(id=session_id, user=user)
        except ChatSession.DoesNotExist:
            return Response(
                {"error": "Session not found."},
                status=status.HTTP_404_NOT_FOUND
            )
    else:
        # Auto-title from first 50 chars of first message
        session = ChatSession.objects.create(
            user=user,
            title=user_text[:50]
        )

    # ── Save user message ───────────────────────────────────────────────────
    user_message = Message.objects.create(
        session=session,
        role='user',
        content=user_text,
    )

    # ── Build conversation history for LLM ─────────────────────────────────
    recent_messages = session.get_recent_messages(limit=10)
    history = [
        {"role": msg.role, "content": msg.content}
        for msg in recent_messages
    ]

    # ── Call AI engine ──────────────────────────────────────────────────────
    ai_text, tokens_used = get_ai_response(
        messages=history,
        language=language,
        user=user,
    )

    # ── Save AI response ────────────────────────────────────────────────────
    ai_message = Message.objects.create(
        session=session,
        role='assistant',
        content=ai_text,
        tokens_used=tokens_used,
    )

    # Update session timestamp
    session.save()

    return Response({
        "session_id": session.id,
        "user_message": MessageSerializer(user_message).data,
        "ai_message": MessageSerializer(ai_message).data,
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def session_messages(request, session_id):
    """
    GET /api/chat/sessions/<id>/messages/
    Returns paginated messages for a session.
    """
    try:
        session = ChatSession.objects.get(id=session_id, user=request.user)
    except ChatSession.DoesNotExist:
        return Response({"error": "Session not found."}, status=404)

    messages = session.messages.order_by('timestamp')
    serializer = MessageSerializer(messages, many=True)
    return Response({
        "session_id": session.id,
        "title": session.title,
        "messages": serializer.data,
    })
