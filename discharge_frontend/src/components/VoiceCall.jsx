import { useEffect, useState } from "react";
import { ConversationProvider, useConversation } from "@elevenlabs/react";
import { apiPost } from "../api";

function toChatMessage(msg) {
  const text = (msg?.message ?? "").trim();
  if (!text) return null;
  const role = msg.role ?? (msg.source === "user" ? "user" : "assistant");
  return { role: role === "user" ? "user" : "assistant", content: text };
}

function VoiceCallControls({ token, error, setError }) {
  const conversation = useConversation();
  const [starting, setStarting] = useState(false);
  const live = conversation.status === "connected";

  useEffect(() => {
    return () => {
      conversation.endSession?.();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  async function startCall() {
    setError(null);
    setStarting(true);
    try {
      await navigator.mediaDevices.getUserMedia({ audio: true });
      const session = await apiPost(`/patient/${token}/voice-session`, {});
      await conversation.startSession({
        conversationToken: session.conversation_token,
        connectionType: "webrtc",
        customLlmExtraBody: { voice_session_id: session.voice_session_id },
      });
    } catch (err) {
      setError(err?.message || "Couldn't start the call. Please try again.");
    } finally {
      setStarting(false);
    }
  }

  return (
    <div className="voice-call">
      {live ? (
        <button className="btn voice-btn is-live" onClick={() => conversation.endSession()}>
          ■ End call
        </button>
      ) : (
        <button className="btn btn-primary voice-btn" onClick={startCall} disabled={starting}>
          {starting ? "Connecting…" : "📞 Talk to Dr. Heart"}
        </button>
      )}
      {live && (
        <span className="voice-status" aria-live="polite">
          {conversation.isSpeaking ? "Dr. Heart is speaking…" : "Listening…"}
        </span>
      )}
      {error && <p className="share-error" role="alert">{error}</p>}
    </div>
  );
}

export default function VoiceCall({ token, onTranscript }) {
  const [error, setError] = useState(null);

  return (
    <ConversationProvider
      onMessage={(msg) => {
        const chat = toChatMessage(msg);
        if (chat) onTranscript(chat);
      }}
      onError={(err) => {
        console.error("Voice call error:", err);
        setError("The call had a problem. Please try again.");
      }}
    >
      <VoiceCallControls token={token} error={error} setError={setError} />
    </ConversationProvider>
  );
}