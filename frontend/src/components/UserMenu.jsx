import { useEffect, useRef, useState } from "react";
import { useAuth } from "../hooks/useAuth.jsx";
import ProfilePanel from "./ProfilePanel.jsx";

export default function UserMenu() {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const ref = useRef(null);

  useEffect(() => {
    function handleClickOutside(e) {
      if (ref.current && !ref.current.contains(e.target)) setOpen(false);
    }
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((v) => !v)}
        className="flex items-center gap-2 rounded-full px-2 py-1 transition hover:bg-gray-100"
      >
        <span className="flex h-8 w-8 items-center justify-center rounded-full bg-riwi-slateblue text-sm font-semibold text-white">
          {user?.full_name?.[0]?.toUpperCase()}
        </span>
        <span className="hidden text-sm font-medium text-gray-700 sm:inline">{user?.full_name}</span>
      </button>
      {open && (
        <div className="absolute right-0 z-50 mt-2 w-80 max-w-[90vw] overflow-hidden rounded-xl border border-gray-100 bg-white shadow-xl">
          <ProfilePanel />
        </div>
      )}
    </div>
  );
}
