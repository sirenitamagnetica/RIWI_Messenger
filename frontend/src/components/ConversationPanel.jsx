import { useEffect, useState } from "react";
import { useAuth } from "../hooks/useAuth.jsx";
import { useI18n } from "../hooks/useI18n.jsx";
import { useChannels } from "../hooks/useChannels.js";
import { useMessages } from "../hooks/useMessages.js";
import { api } from "../services/api.js";
import AddMemberModal from "./AddMemberModal.jsx";
import ChannelList from "./ChannelList.jsx";
import CreateChannelModal from "./CreateChannelModal.jsx";
import MessageInput from "./MessageInput.jsx";
import MessageList from "./MessageList.jsx";

export default function ConversationPanel() {
  const { t } = useI18n();
  const { user } = useAuth();
  const { channels, status: channelsStatus, refresh } = useChannels();
  const [selectedId, setSelectedId] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showAddMemberModal, setShowAddMemberModal] = useState(false);
  const {
    messages,
    status: messagesStatus,
    hasMore,
    loadingMore,
    loadMore,
    send,
    retry,
    edit,
    remove,
    markRead,
  } = useMessages(selectedId);

  const selectedChannel = channels.find((c) => c.rw_channel_id === selectedId);

  useEffect(() => {
    if (selectedId) markRead();
  }, [selectedId, messages.length, markRead]);

  useEffect(() => {
    refresh();
  }, [selectedId, refresh]);

  const handleArchive = (channelId) => api.put(`/channels/${channelId}/archive`).then(refresh);
  const handleUnarchive = (channelId) => api.put(`/channels/${channelId}/unarchive`).then(refresh);
  const handleMute = (channelId) => api.put(`/channels/${channelId}/mute`, { muted: true }).then(refresh);
  const handleUnmute = (channelId) => api.put(`/channels/${channelId}/mute`, { muted: false }).then(refresh);
  const handleDelete = (channelId) => {
    api
      .del(`/channels/${channelId}`)
      .then(() => {
        if (selectedId === channelId) setSelectedId(null);
        refresh();
      })
      .catch(() => window.alert(t("channels.deleteError")));
  };

  return (
    <div className="flex h-full min-h-0">
      <div
        className={`flex w-full shrink-0 flex-col border-r border-gray-200 bg-white sm:w-72 ${
          selectedId ? "hidden sm:flex" : "flex"
        }`}
      >
        <div className="flex items-center justify-between border-b border-gray-100 px-4 py-3 font-semibold text-gray-800">
          {t("conversation.title")}
          <button
            onClick={() => setShowCreateModal(true)}
            className="rounded-full bg-riwi-purple px-2 py-0.5 text-sm text-white hover:opacity-90"
            title={t("channels.createTitle")}
          >
            +
          </button>
        </div>
        <ChannelList
          channels={channels}
          status={channelsStatus}
          selectedId={selectedId}
          onSelect={setSelectedId}
          isAdmin={user?.role === "ADMIN"}
          onArchive={handleArchive}
          onUnarchive={handleUnarchive}
          onMute={handleMute}
          onUnmute={handleUnmute}
          onDelete={handleDelete}
        />
      </div>

      <div className={`flex min-h-0 flex-1 flex-col ${selectedId ? "flex" : "hidden sm:flex"}`}>
        {selectedId ? (
          <>
            <div className="flex items-center justify-between gap-2 border-b border-gray-100 bg-white px-4 py-3">
              <div className="flex items-center gap-2">
                <button className="sm:hidden" onClick={() => setSelectedId(null)}>
                  ←
                </button>
                <span className="font-semibold text-gray-800">
                  {selectedChannel?.rw_is_private ? "🔒 " : "# "}
                  {selectedChannel?.rw_channel_name}
                </span>
              </div>
              <button
                onClick={() => setShowAddMemberModal(true)}
                className="text-sm text-riwi-purple hover:underline"
              >
                {t("channels.addMember")}
              </button>
            </div>
            <MessageList
              messages={messages}
              status={messagesStatus}
              hasMore={hasMore}
              loadingMore={loadingMore}
              loadMore={loadMore}
              currentUserId={user?.id}
              onEdit={edit}
              onDelete={remove}
              onRetry={retry}
            />
            <MessageInput onSend={send} />
          </>
        ) : (
          <div className="flex flex-1 items-center justify-center text-sm text-gray-400">
            {t("messages.selectChannel")}
          </div>
        )}
      </div>

      {showCreateModal && (
        <CreateChannelModal onClose={() => setShowCreateModal(false)} onCreated={refresh} />
      )}
      {showAddMemberModal && selectedId && (
        <AddMemberModal
          channelId={selectedId}
          onClose={() => setShowAddMemberModal(false)}
          onAdded={refresh}
        />
      )}
    </div>
  );
}
