import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";

function ChannelActions({ channel, isAdmin, onArchive, onUnarchive, onMute, onUnmute, onDelete, t }) {
  const [open, setOpen] = useState(false);

  return (
    <div className="relative">
      <button
        onClick={(e) => {
          e.stopPropagation();
          setOpen((v) => !v);
        }}
        className="rounded px-1 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
      >
        ⋮
      </button>
      {open && (
        <div
          onClick={(e) => e.stopPropagation()}
          className="absolute right-0 z-10 mt-1 w-44 rounded-lg border border-gray-100 bg-white py-1 text-sm shadow-lg"
        >
          {channel.rw_archived_at ? (
            <button
              onClick={() => {
                onUnarchive(channel.rw_channel_id);
                setOpen(false);
              }}
              className="block w-full px-3 py-1.5 text-left hover:bg-gray-50"
            >
              {t("channels.unarchive")}
            </button>
          ) : (
            <button
              onClick={() => {
                onArchive(channel.rw_channel_id);
                setOpen(false);
              }}
              className="block w-full px-3 py-1.5 text-left hover:bg-gray-50"
            >
              {t("channels.archive")}
            </button>
          )}
          {channel.rw_muted ? (
            <button
              onClick={() => {
                onUnmute(channel.rw_channel_id);
                setOpen(false);
              }}
              className="block w-full px-3 py-1.5 text-left hover:bg-gray-50"
            >
              {t("channels.unmute")}
            </button>
          ) : (
            <button
              onClick={() => {
                onMute(channel.rw_channel_id);
                setOpen(false);
              }}
              className="block w-full px-3 py-1.5 text-left hover:bg-gray-50"
            >
              {t("channels.mute")}
            </button>
          )}
          {isAdmin && (
            <button
              onClick={() => {
                onDelete(channel.rw_channel_id);
                setOpen(false);
              }}
              className="block w-full px-3 py-1.5 text-left text-riwi-coral hover:bg-gray-50"
            >
              {t("channels.delete")}
            </button>
          )}
        </div>
      )}
    </div>
  );
}

function ChannelRow({ channel, selectedId, onSelect, ...actions }) {
  return (
    <li>
      <div
        onClick={() => onSelect(channel.rw_channel_id)}
        className={`flex w-full cursor-pointer items-start gap-2 px-4 py-3 text-left transition hover:bg-gray-50 ${
          selectedId === channel.rw_channel_id ? "bg-riwi-purple/10" : ""
        }`}
      >
        <div className="min-w-0 flex-1">
          <div className="flex items-center justify-between gap-2">
            <span className="truncate font-medium text-gray-800">
              {channel.rw_is_private ? "🔒 " : "# "}
              {channel.rw_channel_name}
              {channel.rw_muted && <span className="ml-1 text-gray-400">🔕</span>}
            </span>
            {channel.rw_unread_count > 0 && !channel.rw_muted && (
              <span className="flex h-5 min-w-[1.25rem] items-center justify-center rounded-full bg-riwi-coral px-1 text-xs font-semibold text-white">
                {channel.rw_unread_count}
              </span>
            )}
          </div>
          {channel.rw_last_message_content && (
            <p className="truncate text-sm text-gray-500">
              {channel.rw_last_message_sender ? `${channel.rw_last_message_sender}: ` : ""}
              {channel.rw_last_message_content}
            </p>
          )}
        </div>
        <ChannelActions channel={channel} {...actions} />
      </div>
    </li>
  );
}

export default function ChannelList({
  channels,
  status,
  selectedId,
  onSelect,
  isAdmin,
  onArchive,
  onUnarchive,
  onMute,
  onUnmute,
  onDelete,
}) {
  const { t } = useI18n();
  const [showArchived, setShowArchived] = useState(false);

  if (status === "loading") {
    return <p className="p-4 text-sm text-gray-400">{t("conversation.loading")}</p>;
  }
  if (status === "error") {
    return <p className="p-4 text-sm text-riwi-coral">{t("conversation.error")}</p>;
  }
  if (channels.length === 0) {
    return <p className="p-4 text-sm text-gray-400">{t("conversation.empty")}</p>;
  }

  const active = channels.filter((c) => !c.rw_archived_at);
  const archived = channels.filter((c) => c.rw_archived_at);
  const rowProps = { isAdmin, onArchive, onUnarchive, onMute, onUnmute, onDelete, t };

  return (
    <div className="overflow-y-auto">
      <ul className="divide-y divide-gray-100">
        {active.map((c) => (
          <ChannelRow
            key={c.rw_channel_id}
            channel={c}
            selectedId={selectedId}
            onSelect={onSelect}
            {...rowProps}
          />
        ))}
      </ul>
      {archived.length > 0 && (
        <div className="border-t border-gray-100">
          <button
            onClick={() => setShowArchived((v) => !v)}
            className="w-full px-4 py-2 text-left text-xs font-medium text-gray-400 hover:bg-gray-50"
          >
            {showArchived ? "▾" : "▸"} {t("channels.archived")} ({archived.length})
          </button>
          {showArchived && (
            <ul className="divide-y divide-gray-100 opacity-60">
              {archived.map((c) => (
                <ChannelRow
                  key={c.rw_channel_id}
                  channel={c}
                  selectedId={selectedId}
                  onSelect={onSelect}
                  {...rowProps}
                />
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
}
