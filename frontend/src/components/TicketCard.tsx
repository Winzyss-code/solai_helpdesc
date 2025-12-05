import { Link } from "react-router-dom";
import { Ticket } from "../types";

interface Props {
  ticket: Ticket;
}

const TicketCard = ({ ticket }: Props) => (
  <div className="border rounded p-3 bg-white shadow-sm">
    <div className="flex justify-between">
      <div>
        <h3 className="font-semibold text-lg">{ticket.title}</h3>
        <p className="text-sm text-gray-600 line-clamp-2">{ticket.description}</p>
        <div className="text-xs text-gray-500 mt-2">
          {ticket.status} · {ticket.department || "service-desk"} · {ticket.language}
        </div>
      </div>
      <Link to={`/tickets/${ticket.id}`} className="text-blue-600 text-sm">
        View
      </Link>
    </div>
  </div>
);

export default TicketCard;




