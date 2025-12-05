import { api } from "./client";

export interface KBFile {
  name: string;
  size: number;
  modified: number;
}

export interface KBStatus {
  index_exists: boolean;
  docs_exists: boolean;
  index_loaded: boolean;
  doc_count: number;
  kb_path: string;
  index_path: string;
}

export const kbApi = {
  listFiles: async (): Promise<{ files: KBFile[]; path: string }> => {
    const res = await api.get("/kb/files");
    return res.data;
  },

  getFile: async (filename: string): Promise<string> => {
    const res = await api.get(`/kb/files/${filename}`, {
      responseType: "text",
    });
    return res.data;
  },

  uploadFile: async (file: File): Promise<{ message: string; filename: string }> => {
    const formData = new FormData();
    formData.append("file", file);
    const res = await api.post("/kb/upload", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return res.data;
  },

  deleteFile: async (filename: string): Promise<{ message: string; filename: string }> => {
    const res = await api.delete(`/kb/files/${filename}`);
    return res.data;
  },

  getStatus: async (): Promise<KBStatus> => {
    const res = await api.get("/kb/status");
    return res.data;
  },

  rebuildIndex: async (): Promise<{ message: string }> => {
    const res = await api.post("/kb/rebuild");
    return res.data;
  },
};

