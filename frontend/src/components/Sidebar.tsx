import type { Conversation } from "../api";

interface Props {
  conversations: Conversation[];
  activeId: string | null;
  disabled: boolean;
  onSelect: (id: string) => void;
  onNew: () => void;
  onDelete: (id: string) => void;
}

export default function Sidebar({
  conversations,
  activeId,
  disabled,
  onSelect,
  onNew,
  onDelete,
}: Props) {
  return (
    <aside className="sidebar">
      <h1>Voice Assistant</h1>
      <button className="new-chat" onClick={onNew} disabled={disabled}>
        New conversation
      </button>
      <nav aria-label="Past conversations">
        {conversations.length === 0 && <p className="hint">Past conversations appear here.</p>}
        <ul>
          {conversations.map(({ id, title }) => (
            <li key={id} className={id === activeId ? "active" : ""}>
              <button
                className="chat-title"
                aria-current={id === activeId}
                onClick={() => onSelect(id)}
                disabled={disabled}
              >
                {title}
              </button>
              <button
                className="delete"
                aria-label={`Delete ${title}`}
                onClick={() => onDelete(id)}
                disabled={disabled}
              >
                ×
              </button>
            </li>
          ))}
        </ul>
      </nav>
    </aside>
  );
}
