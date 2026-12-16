
import BackendStatus from "../components/backend-status";
import ChatBox from "../components/chat-box";

export default function Home() {
  return (
    <main style={{ padding: 32 }}>
      <h1>IntelliDesk</h1>

      <BackendStatus />

      <ChatBox />
    </main>
  );
}
