import { useEffect, useState } from "react";
import {
  deleteConversation,
  getConversations,
  getMessages,
  sendVoice,
  type Conversation,
  type Message,
} from "./api";
import MessageList from "./components/MessageList";
import Sidebar from "./components/Sidebar";
import TalkButton from "./components/TalkButton";
import { speak, stopSpeaking } from "./speech";
import { useRecorder } from "./useRecorder";

export default function App() {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isBusy, setIsBusy] = useState(false);
  const [error, setError] = useState("");
  const recorder = useRecorder(handleRecording);

  useEffect(() => {
    getConversations().then(setConversations).catch(showError);
  }, []);

  function showError(problem: unknown) {
    setError(problem instanceof Error ? problem.message : "Something went wrong.");
  }

  /** Runs one task at a time and shows any error it throws. */
  async function run(task: () => Promise<void>) {
    setError("");
    setIsBusy(true);
    try {
      await task();
    } catch (problem) {
      showError(problem);
    } finally {
      setIsBusy(false);
    }
  }

  function handleRecording(audio: Blob) {
    run(async () => {
      const { conversation, messages: added } = await sendVoice(audio, activeId);
      if (!activeId) setConversations((current) => [conversation, ...current]);
      setActiveId(conversation.id);
      setMessages((current) => [...current, ...added]);
      const reply = added[added.length - 1];
      speak(reply.content, reply.language);
    });
  }

  function handleTalk() {
    if (recorder.isRecording) {
      recorder.stop();
      return;
    }
    stopSpeaking();
    run(recorder.start);
  }

  function startNew() {
    stopSpeaking();
    setError("");
    setActiveId(null);
    setMessages([]);
  }

  function openConversation(id: string) {
    stopSpeaking();
    run(async () => {
      setMessages(await getMessages(id));
      setActiveId(id);
    });
  }

  function removeConversation(id: string) {
    if (!window.confirm("Delete this conversation?")) return;
    run(async () => {
      await deleteConversation(id);
      setConversations((current) => current.filter((item) => item.id !== id));
      if (id === activeId) startNew();
    });
  }

  return (
    <div className="app">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        disabled={isBusy || recorder.isRecording}
        onSelect={openConversation}
        onNew={startNew}
        onDelete={removeConversation}
      />
      <main>
        <MessageList messages={messages} />
        <footer>
          {error && <p className="error" role="alert">{error}</p>}
          <TalkButton isRecording={recorder.isRecording} isBusy={isBusy} onClick={handleTalk} />
        </footer>
      </main>
    </div>
  );
}
