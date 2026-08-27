import { useCallback, useEffect, useState } from "react";
import { api } from "../services/api.js";

export function useChannels() {
  const [channels, setChannels] = useState([]);
  const [status, setStatus] = useState("loading"); // loading | ready | error

  const refresh = useCallback(async () => {
    try {
      const data = await api.get("/channels");
      setChannels(data);
      setStatus("ready");
    } catch {
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    refresh();
  }, [refresh]);

  return { channels, status, refresh };
}
