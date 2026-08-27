import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";
import { api } from "../services/api.js";

export default function CopilotPanel() {
  const { t } = useI18n();
  const [question, setQuestion] = useState("");
  const [thread, setThread] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const q = question.trim();
    if (!q || loading) return;
    setQuestion("");
    setThread((prev) => [...prev, { role: "user", content: q }]);
    setLoading(true);
    try {
      const res = await api.post("/copilot/ask", { question: q });
      setThread((prev) => [
        ...prev,
        { role: "assistant", content: res.answer, citations: res.citations },
      ]);
    } catch {
      setThread((prev) => [...prev, { role: "assistant", content: t("copilot.error"), error: true }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex h-full min-h-0 flex-col bg-white">
      <div className="border-b border-gray-100 px-4 py-3 font-semibold text-gray-800">
        {t("copilot.title")}
      </div>
      <div className="flex-1 space-y-3 overflow-y-auto px-4 py-3">
        {thread.length === 0 && (
          <p className="mt-6 text-center text-sm text-gray-400">{t("copilot.empty")}</p>
        )}
        {thread.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div
              className={`max-w-[85%] rounded-2xl px-3 py-2 text-sm shadow-sm ${
                m.role === "user"
                  ? "bg-riwi-purple text-white"
                  : m.error
                    ? "bg-riwi-coral/10 text-riwi-coral"
                    : "bg-gray-100 text-gray-800"
              }`}
            >
              <p className="whitespace-pre-wrap break-words">{m.content}</p>
              {m.citations?.length > 0 && (
                <div className="mt-2 border-t border-black/10 pt-1 text-xs opacity-80">
                  <p className="font-semibold">{t("copilot.sources")}</p>
                  <ul className="list-inside list-disc">
                    {m.citations.map((c, idx) => (
                      <li key={idx}>{c.rw_channel_name}: {c.rw_content}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && <p className="text-sm italic text-gray-400">{t("copilot.thinking")}</p>}
      </div>
      <form onSubmit={handleSubmit} className="flex gap-2 border-t border-gray-200 p-3">
        <input
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          placeholder={t("copilot.placeholder")}
          className="flex-1 rounded-full border border-gray-300 px-4 py-2 text-sm focus:border-riwi-purple focus:outline-none focus:ring-1 focus:ring-riwi-purple"
        />
        <button
          type="submit"
          disabled={loading}
          className="rounded-full bg-riwi-teal px-4 py-2 text-sm font-medium text-white transition hover:opacity-90 disabled:opacity-50"
        >
          {t("copilot.send")}
        </button>
      </form>
    </div>
  );
}
