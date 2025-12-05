import { useEffect, useState } from "react";
import TicketCard from "../components/TicketCard";
import { Ticket } from "../types";
import { fetchTickets, createTicket } from "../api/tickets";

const TicketsList = () => {
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");

  const load = async () => {
    const res = await fetchTickets();
    setTickets(res.items);
  };

  useEffect(() => {
    load();
  }, []);

  const submit = async () => {
    await createTicket({ title, description });
    setTitle("");
    setDescription("");
    load();
  };

  return (
    <div className="space-y-4">
      <div className="bg-white border rounded p-4 shadow-sm">
        <h2 className="font-semibold mb-2">Create Ticket</h2>
        <div className="space-y-2">
          <input
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="w-full border rounded px-2 py-1"
            placeholder="Title"
          />
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full border rounded px-2 py-1"
            placeholder="Describe the issue"
          />
          <button onClick={submit} className="bg-blue-600 text-white px-3 py-1 rounded">
            Submit
          </button>
        </div>
      </div>
      <div className="grid gap-3">
        {tickets.map((t) => (
          <TicketCard key={t.id} ticket={t} />
        ))}
      </div>
    </div>
  );
};

export default TicketsList;




