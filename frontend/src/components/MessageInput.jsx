import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";

export default function MessageInput({ onSend }) {
  const { t } = useI18n();
  const [value, setValue] = useState("");

  const handleSubmit = (e) => {
    e.preventDefault();
    const content = value.trim();
    if (!content) return;
    onSend(content);
    setValue("");
  };

  return (
    <form onSubmit={handleSubmit} className="flex gap-2 border-t border-gray-200 bg-white p-3">
      <input
        value={value}
        onChange={(e) => setValue(e.target.value)}
        placeholder={t("messages.placeholder")}
        className="flex-1 rounded-full border border-gray-300 px-4 py-2 text-sm focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
      />
      <button
        type="submit"
        className="rounded-full bg-riwi-purple px-4 py-2 text-sm font-medium text-white transition hover:opacity-90"
      >
        {t("messages.send")}
      </button>
    </form>
  );
}
