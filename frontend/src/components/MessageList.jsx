import { useEffect, useRef, useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";

function StatusBadge({ status, onRetry, t }) {
  if (status === "pending") {
    return <span className="text-xs italic text-gray-400">{t("messages.status.pending")}</span>;
  }
  if (status === "failed") {
    return (
      <button onClick={onRetry} className="text-xs font-medium text-riwi-coral underline">
        {t("messages.retry")}
      </button>
    );
  }
  return null;
}

export default function MessageList({
  messages,
  status,
  hasMore,
  loadingMore,
  loadMore,
  currentUserId,
  onEdit,
  onDelete,
  onRetry,
}) {
  const { t } = useI18n();
  const containerRef = useRef(null);
  const prevScrollHeightRef = useRef(0);
  const [editingId, setEditingId] = useState(null);
  const [editValue, setEditValue] = useState("");

  // Preserva la posición de scroll al cargar mensajes más antiguos arriba:
  // guarda el scrollHeight antes de anteponer, y ajusta scrollTop después
  // para que el contenido visible no "salte".
  useEffect(() => {
    const el = containerRef.current;
    if (!el) return;
    const diff = el.scrollHeight - prevScrollHeightRef.current;
    if (diff > 0 && prevScrollHeightRef.current > 0) {
      el.scrollTop = el.scrollTop + diff;
    }
  }, [messages]);

  const handleScroll = () => {
    const el = containerRef.current;
    if (!el) return;
    if (el.scrollTop < 80 && hasMore && !loadingMore) {
      prevScrollHeightRef.current = el.scrollHeight;
      loadMore();
    }
  };

  useEffect(() => {
    if (status === "ready" && messages.length > 0) {
      const el = containerRef.current;
      if (el) el.scrollTop = el.scrollHeight;
    }
  }, [status]);

  if (status === "loading") {
    return <div className="flex-1 p-4 text-sm text-gray-400">{t("messages.loading")}</div>;
  }
  if (status === "error") {
    return <div className="flex-1 p-4 text-sm text-riwi-coral">{t("messages.error")}</div>;
  }

  return (
    <div ref={containerRef} onScroll={handleScroll} className="flex-1 overflow-y-auto px-4 py-3">
      {loadingMore && (
        <p className="mb-2 text-center text-xs text-gray-400">{t("messages.loadingMore")}</p>
      )}
      {messages.length === 0 && (
        <p className="mt-8 text-center text-sm text-gray-400">{t("messages.empty")}</p>
      )}
      <div className="space-y-2">
        {messages.map((m) => {
          const mine = m.user_id === currentUserId;
          const isEditing = editingId === m.id;
          return (
            <div key={m.id} className={`flex ${mine ? "justify-end" : "justify-start"}`}>
              <div
                className={`max-w-[75%] rounded-2xl px-3 py-2 text-sm shadow-sm ${
                  mine ? "bg-riwi-purple text-white" : "bg-white text-gray-800"
                } ${m.clientStatus === "failed" ? "opacity-60" : ""}`}
              >
                {isEditing ? (
                  <form
                    onSubmit={(e) => {
                      e.preventDefault();
                      onEdit(m.id, editValue);
                      setEditingId(null);
                    }}
                    className="flex gap-1"
                  >
                    <input
                      autoFocus
                      value={editValue}
                      onChange={(e) => setEditValue(e.target.value)}
                      className="rounded border border-gray-300 px-2 py-1 text-gray-800"
                    />
                    <button type="submit" className="text-xs underline">
                      OK
                    </button>
                  </form>
                ) : m.deleted_at ? (
                  <p className="italic opacity-70">{t("messages.deleted")}</p>
                ) : (
                  <p className="whitespace-pre-wrap break-words">{m.content}</p>
                )}

                <div className="mt-1 flex items-center gap-2">
                  <span className={`text-[11px] ${mine ? "text-white/70" : "text-gray-400"}`}>
                    {new Date(m.created_at).toLocaleTimeString([], {
                      hour: "2-digit",
                      minute: "2-digit",
                    })}
                  </span>
                  <StatusBadge
                    status={m.clientStatus}
                    onRetry={() => onRetry(m.id)}
                    t={t}
                  />
                  {mine && !m.deleted_at && m.clientStatus === "sent" && !isEditing && (
                    <>
                      <button
                        onClick={() => {
                          setEditingId(m.id);
                          setEditValue(m.content);
                        }}
                        className="text-[11px] underline opacity-70 hover:opacity-100"
                      >
                        {t("messages.edit")}
                      </button>
                      <button
                        onClick={() => onDelete(m.id)}
                        className="text-[11px] underline opacity-70 hover:opacity-100"
                      >
                        {t("messages.delete")}
                      </button>
                    </>
                  )}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
