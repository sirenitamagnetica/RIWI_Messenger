import { useAuth } from "./hooks/useAuth.jsx";
import LoginPage from "./pages/LoginPage.jsx";
import ChatLayout from "./components/ChatLayout.jsx";

export default function App() {
  const { isAuthenticated, ready } = useAuth();

  if (!ready) return null;

  return isAuthenticated ? <ChatLayout /> : <LoginPage />;
}
