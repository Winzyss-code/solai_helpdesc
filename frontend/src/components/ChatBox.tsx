import { useState } from "react";
import { resolveText } from "../api/ai";

const ChatBox = () => {
  const [input, setInput] = useState("");
  const [history, setHistory] = useState<{ q: string; a: string }[]>([]);
  const [loading, setLoading] = useState(false);

  const send = async () => {
    if (!input) return;
    setLoading(true);
    const res = await resolveText(input);
    setHistory((h) => [...h, { q: input, a: res.answer }]);
    setInput("");
    setLoading(false);
  };

  return (
    <div className="border rounded p-4 bg-white shadow-sm">
      <h3 className="font-semibold mb-2">AI Assistant</h3>
      <div className="space-y-2 max-h-60 overflow-y-auto">
        {history.map((item, idx) => (
          <div key={idx} className="text-sm">
            <div className="font-semibold">Q: {item.q}</div>
            <div className="text-gray-700">A: {item.a}</div>
          </div>
        ))}
      </div>
      <div className="mt-3 flex space-x-2">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          className="flex-1 border rounded px-2 py-1"
          placeholder="Ask the KB..."
        />
        <button onClick={send} disabled={loading} className="bg-blue-600 text-white px-3 py-1 rounded">
          {loading ? "..." : "Send"}
        </button>
      </div>
    </div>
  );
};

export default ChatBox;




