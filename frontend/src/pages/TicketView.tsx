import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { fetchTicket } from "../api/tickets";
import { summarizeText, resolveText } from "../api/ai";
import SummaryBox from "../components/SummaryBox";
import { Ticket } from "../types";

const TicketView = () => {
  const { id } = useParams();
  const [ticket, setTicket] = useState<Ticket | null>(null);
  const [summary, setSummary] = useState("");
  const [resolution, setResolution] = useState("");

  useEffect(() => {
    if (id) {
      fetchTicket(id).then(setTicket);
    }
  }, [id]);

  const runSummary = async () => {
    if (!ticket) return;
    const res = await summarizeText(ticket.description);
    setSummary(res.summary);
  };

  const autoResolve = async () => {
    if (!ticket) return;
    const res = await resolveText(ticket.description);
    setResolution(res.answer);
  };

  if (!ticket) return <div>Loading...</div>;

  return (
    <div className="space-y-3">
      <div className="bg-white border rounded p-4 shadow-sm">
        <h1 className="text-2xl font-bold">{ticket.title}</h1>
        <p className="text-gray-700 mt-2">{ticket.description}</p>
        <div className="text-sm text-gray-500 mt-2">
          Status: {ticket.status} · Priority: {ticket.priority || "TBD"} · Dept:{" "}
          {ticket.department || "TBD"}
        </div>
      </div>
      <div className="flex gap-3">
        <button onClick={runSummary} className="bg-gray-200 px-3 py-1 rounded">
          Summarize
        </button>
        <button onClick={autoResolve} className="bg-blue-600 text-white px-3 py-1 rounded">
          Auto-resolve
        </button>
      </div>
      {summary && <SummaryBox summary={summary} />}
      {resolution && (
        <div className="bg-green-50 border rounded p-3 text-sm">
          <div className="font-semibold mb-1">Suggested resolution</div>
          <div>{resolution}</div>
        </div>
      )}
    </div>
  );
};

export default TicketView;




