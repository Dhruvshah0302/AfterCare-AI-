import { useEffect, useRef, useState } from "react";
import { apiPost } from "../api";
import HeartDoc from "./HeartDoc";
import VoiceCall from "./VoiceCall";

const SpeechRecognition =
  typeof window !== "undefined" && (window.SpeechRecognition || window.webkitSpeechRecognition);

export default function ChatBox({ token }) {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [error, setError] = useState(null);
  const [open, setOpen] = useState(false);
  const logRef = useRef(null);
  const [listening, setListening] = useState(false);
  const recognitionRef = useRef(null);

   useEffect(() => {
    return () => recognitionRef.current?.abort();
  }, []);

  useEffect(() => {
    logRef.current?.scrollTo({ top: logRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending, open]);

  async function sendMessage(rawText) {
    const text = rawText.trim();
    if (!text || sending) return;

    const next = [...messages, { role: "user", content: text }];
    setMessages(next);
    setInput("");
    setSending(true);
    setError(null);

    try {
      const data = await apiPost(`/patient/${token}/chat`, { messages: next });
      setMessages([...next, { role: "assistant", content: data.reply }]);
    } catch (err) {
      setError(err.message);
    } finally {
      setSending(false);
    }
  }

  function handleSubmit(e) {
    e.preventDefault();
    sendMessage(input);
  }

  function startListening() {
    if (!SpeechRecognition || sending) return;

    const rec = new SpeechRecognition();
    rec.lang = "en-IN";
    rec.interimResults = true;
    rec.maxAlternatives = 1;

    let finalText = "";

    rec.onresult = (event) => {
      const transcript = Array.from(event.results)
        .map((result) => result[0].transcript)
        .join("");
      setInput(transcript);
      finalText = transcript;
    };

    rec.onerror = (event) => {
      setError(
        event.error === "not-allowed"
          ? "Microphone access is blocked. Please allow it in your browser to use voice."
          : "Sorry, I couldn't hear that. Please try again."
      );
    };

    rec.onend = () => {
      setListening(false);
      if (finalText.trim()) sendMessage(finalText);
    };

    recognitionRef.current = rec;
    setError(null);
    setListening(true);
    rec.start();
  }

  function stopListening() {
    recognitionRef.current?.stop();
  }

  if (!open) {
    return (
      <div className="chat-launcher-wrap">
        <HeartDoc size={72} />
        <button className="chat-launcher" onClick={() => setOpen(true)}>
          💬 Ask about your summary
        </button>
      </div>
    );
  }

  return (
    <section className="chat-box chat-floating" role="dialog" aria-label="Ask about your summary">
      <HeartDoc size={64} className="heartdoc-peek" />
      <div className="chat-header">
        <h3>Ask about your summary</h3>
        <button className="chat-close" onClick={() => setOpen(false)} aria-label="Close chat">×</button>
      </div>

      <div className="chat-log" aria-live="polite" ref={logRef}>
        {messages.length === 0 && (
          <p className="chat-hint">Try: "What are my medicines?" or "When is my follow-up?"</p>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`chat-msg chat-${m.role}`}>{m.content}</div>
        ))}
        {sending && <div className="chat-msg chat-assistant chat-typing">Thinking…</div>}
      </div>

      {error && <p className="share-error" role="alert">{error}</p>}
      
      <VoiceCall
        token={token}
        onTranscript={(m) => setMessages((prev) => [...prev, m])}
      />
      <form className="chat-form" onSubmit={handleSubmit}>
        <label htmlFor="chat-input" className="visually-hidden">Your question</label>
        <input
          id="chat-input"
          className="chat-input"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={1000}
          autoComplete="off"
        />
        {/* {SpeechRecognition && (
          <button
            type="button"
            className={`btn mic-btn${listening ? " is-listening" : ""}`}
            onClick={listening ? stopListening : startListening}
            disabled={sending}
            aria-pressed={listening}
            aria-label={listening ? "Stop listening" : "Speak your question"}
          >
            {listening ? "■" : "🗣️"}
          </button>
        )} */}
        <button className="btn btn-primary" disabled={sending || !input.trim()}>
          Send
        </button>
      </form>

      <p className="chat-note">
        This assistant explains your summary. It can't replace your care team.
        In an emergency, call your local emergency number.
      </p>
    </section>
  );
}