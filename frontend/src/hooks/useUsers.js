import { useEffect, useState } from "react";
import { api } from "../services/api.js";

export function useUsers() {
  const [users, setUsers] = useState([]);

  useEffect(() => {
    api
      .get("/users")
      .then(setUsers)
      .catch(() => setUsers([]));
  }, []);

  return { users };
}
