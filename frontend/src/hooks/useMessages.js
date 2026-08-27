import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "../services/api.js";
import { connectChannelSocket } from "../services/ws.js";

const PAGE_SIZE = 30;

function sortByCreatedAsc(list) {
  return [...list].sort((a, b) => new Date(a.created_at) - new Date(b.created_at));
}

export function useMessages(channelId) {
  const [messages, setMessages] = useState([]);
  const [status, setStatus] = useState("idle"); // idle | loading | ready | error
  const [loadingMore, setLoadingMore] = useState(false);
  const [hasMore, setHasMore] = useState(true);
  const messagesRef = useRef(messages);
  messagesRef.current = messages;

  const upsert = useCallback((incoming) => {
    setMessages((prev) => {
      const withoutDup = prev.filter((m) => m.id !== incoming.id);
      return sortByCreatedAsc([...withoutDup, incoming]);
    });
  }, []);

  useEffect(() => {
    if (!channelId) return;
    let cancelled = false;
    setStatus("loading");
    setHasMore(true);

    api
      .get(`/channels/${channelId}/messages?limit=${PAGE_SIZE}`)
      .then((page) => {
        if (cancelled) return;
        setMessages(sortByCreatedAsc(page).map((m) => ({ ...m, clientStatus: "sent" })));
        setHasMore(page.length === PAGE_SIZE);
        setStatus("ready");
      })
      .catch(() => {
        if (!cancelled) setStatus("error");
      });

    const socket = connectChannelSocket(channelId, {
      onMessage: (event) => {
        if (event.type === "message.created" || event.type === "message.updated") {
          upsert({ ...event.message, clientStatus: "sent" });
        } else if (event.type === "message.deleted") {
          upsert({ ...event.message, clientStatus: "sent" });
        }
      },
    });

    return () => {
      cancelled = true;
      socket.close();
    };
  }, [channelId, upsert]);

  const loadMore = useCallback(async () => {
    const oldest = messagesRef.current[0];
    if (!oldest || loadingMore || !hasMore) return;
    setLoadingMore(true);
    try {
      const params = new URLSearchParams({
        limit: String(PAGE_SIZE),
        cursor_created_at: oldest.created_at,
        cursor_message_id: oldest.id,
      });
      const page = await api.get(`/channels/${channelId}/messages?${params.toString()}`);
      setMessages((prev) => sortByCreatedAsc([...page.map((m) => ({ ...m, clientStatus: "sent" })), ...prev]));
      setHasMore(page.length === PAGE_SIZE);
    } finally {
      setLoadingMore(false);
    }
  }, [channelId, hasMore, loadingMore]);

  const send = useCallback(
    async (content) => {
      const tempId = `temp-${Date.now()}-${Math.random()}`;
      const optimistic = {
        id: tempId,
        channel_id: channelId,
        content,
        created_at: new Date().toISOString(),
        deleted_at: null,
        clientStatus: "pending",
      };
      setMessages((prev) => sortByCreatedAsc([...prev, optimistic]));

      try {
        const saved = await api.post(`/channels/${channelId}/messages`, { content });
        // El broadcast de WebSocket (que también nos llega a nosotros mismos)
        // puede insertar este mismo mensaje antes de que esta respuesta vuelva;
        // hay que descartar tanto el optimista (tempId) como un posible
        // duplicado ya insertado por el socket con el id real.
        setMessages((prev) => {
          const withoutTempOrDup = prev.filter((m) => m.id !== tempId && m.id !== saved.id);
          return sortByCreatedAsc([...withoutTempOrDup, { ...saved, clientStatus: "sent" }]);
        });
      } catch {
        setMessages((prev) =>
          prev.map((m) => (m.id === tempId ? { ...m, clientStatus: "failed" } : m))
        );
      }
    },
    [channelId]
  );

  const retry = useCallback(
    (tempId) => {
      const failed = messagesRef.current.find((m) => m.id === tempId);
      if (!failed) return;
      setMessages((prev) => prev.filter((m) => m.id !== tempId));
      send(failed.content);
    },
    [send]
  );

  const edit = useCallback(async (messageId, content) => {
    const saved = await api.patch(`/messages/${messageId}`, { content });
    upsert({ ...saved, clientStatus: "sent" });
  }, [upsert]);

  const remove = useCallback(async (messageId) => {
    const saved = await api.del(`/messages/${messageId}`);
    upsert({ ...saved, clientStatus: "sent" });
  }, [upsert]);

  const markRead = useCallback(() => {
    if (!channelId) return;
    api.put(`/channels/${channelId}/read`).catch(() => {});
  }, [channelId]);

  return { messages, status, hasMore, loadingMore, loadMore, send, retry, edit, remove, markRead };
}
