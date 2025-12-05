export interface Ticket {
  id: number;
  title: string;
  description: string;
  language: string;
  category?: string;
  priority?: string;
  department?: string;
  status: string;
  auto_resolved: boolean;
  resolution?: string;
  confidence?: number;
  routing_reason?: string;
}

export interface TicketList {
  total: number;
  items: Ticket[];
}




