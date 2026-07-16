import type {
  Conversation,
  ConversationCreate,
  Message,
  MessageCreate,
} from "@/types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

async function apiFetch<T>(
  path: string,
  options?: RequestInit
): Promise<T> {
  const res = await fetch(`${API_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...options?.headers,
    },
    ...options,
  });

  if (!res.ok) {
    const error = await res.json().catch(() => ({}));
    throw new Error(
      error.detail || `API Error: ${res.status} ${res.statusText}`
    );
  }

  if (res.status === 204) {
    return undefined as T;
  }

  return res.json();
}

export const api = {
  listConversations(): Promise<Conversation[]> {
    return apiFetch("/conversations/");
  },

  createConversation(data: ConversationCreate): Promise<Conversation> {
    return apiFetch("/conversations/", {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  getConversation(id: string): Promise<Conversation> {
    return apiFetch(`/conversations/${id}`);
  },

  deleteConversation(id: string): Promise<void> {
    return apiFetch(`/conversations/${id}`, { method: "DELETE" });
  },

  listMessages(conversationId: string): Promise<Message[]> {
    return apiFetch(`/conversations/${conversationId}/messages/`);
  },

  addMessage(
    conversationId: string,
    data: MessageCreate
  ): Promise<Message> {
    return apiFetch(`/conversations/${conversationId}/messages/`, {
      method: "POST",
      body: JSON.stringify(data),
    });
  },

  chat(conversationId: string, query: string): Promise<Message[]> {
    return apiFetch(`/conversations/${conversationId}/chat/`, {
      method: "POST",
      body: JSON.stringify({ query }),
    });
  },
};
