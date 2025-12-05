import { api } from "./client";
import { Ticket, TicketList } from "../types";

export async function fetchTickets(): Promise<TicketList> {
  const res = await api.get("/tickets");
  return res.data;
}

export async function fetchTicket(id: string): Promise<Ticket> {
  const res = await api.get(`/tickets/${id}`);
  return res.data;
}

export async function createTicket(payload: { title: string; description: string }) {
  const res = await api.post("/tickets", payload);
  return res.data as Ticket;
}




