import { useEffect, useState } from "react";
import { useLanguage } from "../contexts/LanguageContext";
import { kbApi, KBFile, KBStatus } from "../api/kb";

const KBManager = () => {
  const { t } = useLanguage();
  const [files, setFiles] = useState<KBFile[]>([]);
  const [status, setStatus] = useState<KBStatus | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [selectedFile, setSelectedFile] = useState<string | null>(null);
  const [fileContent, setFileContent] = useState("");

  const loadFiles = async () => {
    try {
      setError("");
      const data = await kbApi.listFiles();
      setFiles(data.files);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load files");
    }
  };

  const loadStatus = async () => {
    try {
      const data = await kbApi.getStatus();
      setStatus(data);
    } catch (err: any) {
      console.error("Failed to load status:", err);
    }
  };

  useEffect(() => {
    loadFiles();
    loadStatus();
  }, []);

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    if (!file.name.endsWith(".md")) {
      setError("Only .md files are allowed");
      return;
    }

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      await kbApi.uploadFile(file);
      setSuccess(`File ${file.name} uploaded successfully`);
      await loadFiles();
      e.target.value = ""; // Reset input
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to upload file");
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (filename: string) => {
    if (!confirm(`Delete ${filename}?`)) return;

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      await kbApi.deleteFile(filename);
      setSuccess(`File ${filename} deleted successfully`);
      await loadFiles();
      if (selectedFile === filename) {
        setSelectedFile(null);
        setFileContent("");
      }
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to delete file");
    } finally {
      setLoading(false);
    }
  };

  const handleViewFile = async (filename: string) => {
    try {
      const content = await kbApi.getFile(filename);
      setFileContent(content);
      setSelectedFile(filename);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load file");
    }
  };

  const handleRebuild = async () => {
    if (!confirm("Rebuild FAISS index? This may take a few moments.")) return;

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      await kbApi.rebuildIndex();
      setSuccess("Index rebuilt successfully");
      await loadStatus();
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to rebuild index");
    } finally {
      setLoading(false);
    }
  };

  const formatSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const formatDate = (timestamp: number) => {
    return new Date(timestamp * 1000).toLocaleString();
  };

  return (
    <div className="space-y-4">
      <div className="bg-white border rounded p-4 shadow-sm">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-xl font-semibold">Knowledge Base Manager</h2>
          <button
            onClick={handleRebuild}
            disabled={loading}
            className="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50"
          >
            {loading ? "Rebuilding..." : "Rebuild Index"}
          </button>
        </div>

        {status && (
          <div className="mb-4 p-3 bg-gray-50 rounded text-sm">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              <div>
                <span className="font-medium">Index Status: </span>
                <span className={status.index_loaded ? "text-green-600" : "text-red-600"}>
                  {status.index_loaded ? "✓ Loaded" : "✗ Not Loaded"}
                </span>
              </div>
              <div>
                <span className="font-medium">Documents: </span>
                <span>{status.doc_count}</span>
              </div>
              <div>
                <span className="font-medium">Index File: </span>
                <span className={status.index_exists ? "text-green-600" : "text-red-600"}>
                  {status.index_exists ? "✓" : "✗"}
                </span>
              </div>
              <div>
                <span className="font-medium">Docs File: </span>
                <span className={status.docs_exists ? "text-green-600" : "text-red-600"}>
                  {status.docs_exists ? "✓" : "✗"}
                </span>
              </div>
            </div>
          </div>
        )}

        {error && (
          <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded text-red-700">
            {error}
          </div>
        )}

        {success && (
          <div className="mb-4 p-3 bg-green-50 border border-green-200 rounded text-green-700">
            {success}
          </div>
        )}

        <div className="mb-4">
          <label className="block mb-2 text-sm font-medium">Upload Markdown File</label>
          <input
            type="file"
            accept=".md"
            onChange={handleUpload}
            disabled={loading}
            className="block w-full text-sm text-gray-500 file:mr-4 file:py-2 file:px-4 file:rounded file:border-0 file:text-sm file:font-semibold file:bg-blue-50 file:text-blue-700 hover:file:bg-blue-100 disabled:opacity-50"
          />
        </div>

        <div className="border rounded">
          <div className="p-3 bg-gray-50 border-b font-medium">
            KB Files ({files.length})
          </div>
          {files.length === 0 ? (
            <div className="p-4 text-center text-gray-500">No files found</div>
          ) : (
            <div className="divide-y">
              {files.map((file) => (
                <div key={file.name} className="p-3 flex items-center justify-between hover:bg-gray-50">
                  <div className="flex-1">
                    <button
                      onClick={() => handleViewFile(file.name)}
                      className="text-blue-600 hover:underline font-medium"
                    >
                      {file.name}
                    </button>
                    <div className="text-sm text-gray-500 mt-1">
                      {formatSize(file.size)} • {formatDate(file.modified)}
                    </div>
                  </div>
                  <button
                    onClick={() => handleDelete(file.name)}
                    disabled={loading}
                    className="ml-4 px-3 py-1 text-red-600 hover:bg-red-50 rounded disabled:opacity-50"
                  >
                    Delete
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {selectedFile && (
        <div className="bg-white border rounded p-4 shadow-sm">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold">File: {selectedFile}</h3>
            <button
              onClick={() => {
                setSelectedFile(null);
                setFileContent("");
              }}
              className="text-gray-500 hover:text-gray-700"
            >
              ✕
            </button>
          </div>
          <pre className="bg-gray-50 p-4 rounded overflow-auto max-h-96 text-sm whitespace-pre-wrap">
            {fileContent}
          </pre>
        </div>
      )}
    </div>
  );
};

export default KBManager;
