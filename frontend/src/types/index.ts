export interface Conversation {
  id: string;
  title: string;
  created_at: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: string;
  content: string;
  created_at: string;
}

export interface ConversationCreate {
  title: string;
}

export interface MessageCreate {
  role: string;
  content: string;
}
