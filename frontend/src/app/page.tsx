"use client";

import { useState, useEffect, useCallback } from "react";
import { Sidebar } from "@/components/Sidebar";
import { ChatArea } from "@/components/ChatArea";
import { api } from "@/lib/api";
import type { Conversation, Message } from "@/types";

export default function Home() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState(false);
  const [sending, setSending] = useState(false);

  const loadConversations = useCallback(async () => {
    try {
      const data = await api.listConversations();
      setConversations(data);
    } catch (err) {
      console.error("Failed to load conversations:", err);
    }
  }, []);

  useEffect(() => {
    loadConversations();
  }, [loadConversations]);

  useEffect(() => {
    if (!activeId) {
      setMessages([]);
      return;
    }
    setLoading(true);
    api
      .listMessages(activeId)
      .then(setMessages)
      .catch((err) => console.error("Failed to load messages:", err))
      .finally(() => setLoading(false));
  }, [activeId]);

  const handleNew = async () => {
    const title = `Conversation ${new Date().toLocaleString()}`;
    try {
      const conv = await api.createConversation({ title });
      setConversations((prev) =>
        prev.some((c) => c.id === conv.id) ? prev : [conv, ...prev]
      );
      setActiveId(conv.id);
    } catch (err) {
      console.error("Failed to create conversation:", err);
    }
  };

  const handleDelete = async (id: string) => {
    try {
      await api.deleteConversation(id);
      setConversations((prev) => prev.filter((c) => c.id !== id));
      if (activeId === id) {
        setActiveId(null);
        setMessages([]);
      }
    } catch (err) {
      console.error("Failed to delete conversation:", err);
    }
  };

  const handleSend = async (content: string) => {
    setSending(true);

    try {
      let convId = activeId;
      let isNew = false;

      if (!convId) {
        const title =
          content.length > 40 ? content.slice(0, 40) + "..." : content;
        const conv = await api.createConversation({ title });
        setConversations((prev) =>
          prev.some((c) => c.id === conv.id) ? prev : [conv, ...prev]
        );
        convId = conv.id;
        isNew = true;
      }

      const newMessages = await api.chat(convId, content);

      if (isNew) {
        setActiveId(convId);
        setMessages(newMessages);
      } else {
        setMessages((prev) => [...prev, ...newMessages]);
      }
    } catch (err) {
      console.error("Failed to send message:", err);
    } finally {
      setSending(false);
    }
  };

  const activeConversation = conversations.find(
    (c) => c.id === activeId
  );

  return (
    <div className="flex h-screen overflow-hidden">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={setActiveId}
        onNew={handleNew}
        onDelete={handleDelete}
      />
      <ChatArea
        messages={messages}
        conversationTitle={activeConversation?.title ?? null}
        onSend={handleSend}
        loading={sending}
      />
    </div>
  );
}
