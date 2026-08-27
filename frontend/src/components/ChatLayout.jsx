import { useState } from "react";
import { useI18n } from "../hooks/useI18n.jsx";
import ConversationPanel from "./ConversationPanel.jsx";
import CopilotPanel from "./CopilotPanel.jsx";
import UserMenu from "./UserMenu.jsx";

const TABS = [
  { key: "conversation", labelKey: "nav.conversation", Component: ConversationPanel },
  { key: "copilot", labelKey: "nav.copilot", Component: CopilotPanel },
];

export default function ChatLayout() {
  const { t } = useI18n();
  const [activeTab, setActiveTab] = useState("conversation");

  return (
    <div className="flex h-screen flex-col bg-gray-50">
      <header className="flex items-center justify-between border-b border-gray-200 bg-white px-4 py-2">
        <span className="text-lg font-bold">
          <span className="text-riwi-slateblue">&lt;/</span>
          <span className="text-riwi-spacecadet">Riwi</span>
          <span className="text-riwi-slateblue">&gt;</span>
          <span className="ml-1 font-medium text-gray-500">Messenger</span>
        </span>
        <div className="flex items-center gap-2">
          <nav className="flex gap-1 lg:hidden">
            {TABS.map((tab) => (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key)}
                className={`rounded-full px-3 py-1 text-sm font-medium ${
                  activeTab === tab.key
                    ? "bg-riwi-purple text-white"
                    : "text-gray-500 hover:bg-gray-100"
                }`}
              >
                {t(tab.labelKey)}
              </button>
            ))}
          </nav>
          <UserMenu />
        </div>
      </header>

      {/* Desktop: conversación + copiloto lado a lado. El perfil vive en el
          menú del avatar (arriba a la derecha), no como columna fija. */}
      <main className="hidden min-h-0 flex-1 lg:grid lg:grid-cols-[1fr_360px]">
        <section className="min-h-0 border-r border-gray-200">
          <ConversationPanel />
        </section>
        <section className="min-h-0">
          <CopilotPanel />
        </section>
      </main>

      {/* Mobile/tablet: una zona a la vez, con tabs arriba */}
      <main className="min-h-0 flex-1 lg:hidden">
        {TABS.map(({ key, Component }) => (
          <div key={key} className={`h-full ${activeTab === key ? "block" : "hidden"}`}>
            <Component />
          </div>
        ))}
      </main>
    </div>
  );
}
