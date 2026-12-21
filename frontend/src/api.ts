const API_URL = (import.meta.env.VITE_API_URL ?? "").replace(/\/$/, "");

export interface Conversation {
  id: string;
  title: string;
}

export interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  language: string | null;
}

interface VoiceReply {
  conversation: Conversation;
  messages: Message[];
}

/** A random ID kept in this browser. It links the visitor to their conversations. */
function getClientId(): string {
  let id = localStorage.getItem("clientId");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("clientId", id);
  }
  return id;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_URL}/api${path}`, {
      ...options,
      headers: { "X-Client-Id": getClientId() },
    });
  } catch {
    throw new Error("Can't reach the server. It may be starting up, so try again in a minute.");
  }
  if (!response.ok) {
    const body = await response.json().catch(() => null);
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : "Something went wrong. Please try again.");
  }
  return response.status === 204 ? (undefined as T) : response.json();
}

export const getConversations = () => request<Conversation[]>("/conversations");

export const getMessages = (id: string) => request<Message[]>(`/conversations/${id}/messages`);

export const deleteConversation = (id: string) =>
  request<void>(`/conversations/${id}`, { method: "DELETE" });

export function sendVoice(audio: Blob, conversationId: string | null) {
  const form = new FormData();
  // Safari records mp4. Other browsers record webm.
  form.append("audio", audio, audio.type.includes("mp4") ? "speech.mp4" : "speech.webm");
  if (conversationId) form.append("conversation_id", conversationId);
  return request<VoiceReply>("/voice", { method: "POST", body: form });
}
