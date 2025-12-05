import { api } from "./client";

export async function classifyText(text: string) {
  const res = await api.post("/ai/classify", { text });
  return res.data;
}

export async function summarizeText(text: string) {
  const res = await api.post("/ai/summary", { text });
  return res.data;
}

export async function resolveText(text: string) {
  const res = await api.post("/ai/resolve", { text });
  return res.data;
}




