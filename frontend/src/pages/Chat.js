import React, { useState, useEffect, useRef } from 'react';
import { chatAPI } from '../api/client';
import { useAuth } from '../context/AuthContext';
import toast from 'react-hot-toast';
import {
  Bot, Send, Plus, Trash2, LogOut, MessageSquare,
  User, Globe, ChevronDown, Menu, X
} from 'lucide-react';

// ── Message Bubble ────────────────────────────────────────────────────────────
function MessageBubble({ message }) {
  const isUser = message.role === 'user';
  return (
    <div className={`message ${isUser ? 'message--user' : 'message--ai'}`}>
      <div className="message__avatar">
        {isUser ? <User size={16} /> : <Bot size={16} />}
      </div>
      <div className="message__bubble">
        <p>{message.content}</p>
        <span className="message__time">
          {new Date(message.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
        </span>
      </div>
    </div>
  );
}

// ── Typing Indicator ──────────────────────────────────────────────────────────
function TypingIndicator() {
  return (
    <div className="message message--ai">
      <div className="message__avatar"><Bot size={16} /></div>
      <div className="message__bubble message__bubble--typing">
        <span></span><span></span><span></span>
      </div>
    </div>
  );
}

// ── Main Chat Page ────────────────────────────────────────────────────────────
export default function Chat() {
  const { user, logout } = useAuth();
  const [sessions, setSessions] = useState([]);
  const [activeSession, setActiveSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [language, setLanguage] = useState('en');
  const [typing, setTyping] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [loadingSession, setLoadingSession] = useState(false);
  const bottomRef = useRef(null);
  const inputRef = useRef(null);

  // Load sessions on mount
  useEffect(() => {
    loadSessions();
  }, []);

  // Scroll to bottom on new messages
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, typing]);

  const loadSessions = async () => {
    try {
      const res = await chatAPI.getSessions();
      setSessions(res.data.results || res.data);
    } catch {
      toast.error('Failed to load chat history');
    }
  };

  const openSession = async (session) => {
    setLoadingSession(true);
    setActiveSession(session);
    try {
      const res = await chatAPI.getSession(session.id);
      setMessages(res.data.messages || []);
    } catch {
      toast.error('Failed to load session');
    } finally {
      setLoadingSession(false);
    }
    inputRef.current?.focus();
  };

  const newChat = () => {
    setActiveSession(null);
    setMessages([]);
    inputRef.current?.focus();
  };

  const deleteSession = async (e, id) => {
    e.stopPropagation();
    try {
      await chatAPI.deleteSession(id);
      setSessions((prev) => prev.filter((s) => s.id !== id));
      if (activeSession?.id === id) newChat();
      toast.success('Chat deleted');
    } catch {
      toast.error('Failed to delete');
    }
  };

  const sendMessage = async (e) => {
    e.preventDefault();
    if (!input.trim() || typing) return;

    const text = input.trim();
    setInput('');

    // Optimistically add user message
    const tempUserMsg = {
      id: Date.now(),
      role: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, tempUserMsg]);
    setTyping(true);

    try {
      const res = await chatAPI.sendMessage(text, activeSession?.id, language);
      const { session_id, user_message, ai_message } = res.data;

      // Update session in sidebar
      if (!activeSession) {
        await loadSessions();
        setActiveSession({ id: session_id, title: text.slice(0, 50) });
      }

      // Replace temp message + add AI response
      setMessages((prev) => [
        ...prev.filter((m) => m.id !== tempUserMsg.id),
        user_message,
        ai_message,
      ]);
    } catch (err) {
      toast.error('Failed to send message');
      setMessages((prev) => prev.filter((m) => m.id !== tempUserMsg.id));
    } finally {
      setTyping(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(e);
    }
  };

  return (
    <div className="chat-app">
      {/* ── Sidebar ── */}
      <aside className={`sidebar ${sidebarOpen ? 'sidebar--open' : 'sidebar--closed'}`}>
        <div className="sidebar__header">
          <div className="sidebar__brand">
            <Bot size={20} />
            <span>AI Chatbot</span>
          </div>
          <button className="icon-btn" onClick={() => setSidebarOpen(false)}>
            <X size={18} />
          </button>
        </div>

        <button className="new-chat-btn" onClick={newChat}>
          <Plus size={16} />
          New Chat
        </button>

        <div className="sidebar__sessions">
          {sessions.length === 0 && (
            <p className="sidebar__empty">No chats yet. Start a new conversation!</p>
          )}
          {sessions.map((session) => (
            <div
              key={session.id}
              className={`session-item ${activeSession?.id === session.id ? 'session-item--active' : ''}`}
              onClick={() => openSession(session)}
            >
              <MessageSquare size={14} />
              <span className="session-item__title">
                {session.title || 'New Chat'}
              </span>
              <button
                className="icon-btn session-item__delete"
                onClick={(e) => deleteSession(e, session.id)}
              >
                <Trash2 size={13} />
              </button>
            </div>
          ))}
        </div>

        <div className="sidebar__footer">
          <div className="user-info">
            <div className="user-avatar">
              {user?.first_name?.[0] || user?.username?.[0] || 'U'}
            </div>
            <div className="user-details">
              <span className="user-name">{user?.full_name || user?.username}</span>
              <span className="user-email">{user?.email}</span>
            </div>
          </div>
          <button className="icon-btn logout-btn" onClick={logout} title="Sign out">
            <LogOut size={16} />
          </button>
        </div>
      </aside>

      {/* ── Main Chat Area ── */}
      <main className="chat-main">
        {/* Topbar */}
        <header className="chat-header">
          {!sidebarOpen && (
            <button className="icon-btn" onClick={() => setSidebarOpen(true)}>
              <Menu size={20} />
            </button>
          )}
          <h2 className="chat-header__title">
            {activeSession?.title || 'New Conversation'}
          </h2>
          <div className="language-selector">
            <Globe size={14} />
            <select value={language} onChange={(e) => setLanguage(e.target.value)}>
              <option value="en">English</option>
              <option value="ne">नेपाली</option>
            </select>
            <ChevronDown size={12} />
          </div>
        </header>

        {/* Messages */}
        <div className="chat-messages">
          {messages.length === 0 && !loadingSession && (
            <div className="chat-empty">
              <Bot size={48} />
              <h3>How can I help you today?</h3>
              <p>Ask me anything in English or Nepali</p>
              <div className="chat-suggestions">
                {['Explain machine learning', 'Write a Python function', 'मलाई नेपालबारे बताउनुहोस्'].map((s) => (
                  <button key={s} className="suggestion-chip" onClick={() => setInput(s)}>
                    {s}
                  </button>
                ))}
              </div>
            </div>
          )}

          {loadingSession && (
            <div className="chat-loading">Loading messages...</div>
          )}

          {messages.map((msg) => (
            <MessageBubble key={msg.id} message={msg} />
          ))}

          {typing && <TypingIndicator />}
          <div ref={bottomRef} />
        </div>

        {/* Input */}
        <div className="chat-input-area">
          <form className="chat-input-form" onSubmit={sendMessage}>
            <textarea
              ref={inputRef}
              className="chat-input"
              placeholder="Type a message... (Enter to send, Shift+Enter for new line)"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              rows={1}
            />
            <button
              type="submit"
              className="send-btn"
              disabled={!input.trim() || typing}
            >
              <Send size={18} />
            </button>
          </form>
          <p className="chat-disclaimer">AI can make mistakes. Verify important information.</p>
        </div>
      </main>
    </div>
  );
}
