import { useState } from "react";
import { Link } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  Loader2,
  AlertCircle,
  FileText,
  Trash2,
  Clock,
  CheckCircle2,
} from "lucide-react";
import {
  getHistory,
  deleteTranscription,
  type PaginatedResponse,
} from "../services/historyService";
import type { Transcription } from "../../transcription/services/transcriptionService";

const StatusIcon = ({ status }: { status: string }) => {
  switch (status) {
    case "COMPLETED":
      return <CheckCircle2 className="w-5 h-5 text-secondary" />;
    case "ERROR":
      return <AlertCircle className="w-5 h-5 text-danger" />;
    default:
      return <Loader2 className="w-5 h-5 text-primary animate-spin" />;
  }
};

export const HistoryPage = () => {
  const [page] = useState(1);
  const queryClient = useQueryClient();

  const { data, isLoading, isError } = useQuery<
    PaginatedResponse<Transcription>
  >({
    queryKey: ["history", page],
    queryFn: () => getHistory(page),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => deleteTranscription(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["history"] });
    },
  });

  const handleDelete = (e: React.MouseEvent, id: string) => {
    e.preventDefault();
    if (confirm("¿Estás seguro de eliminar esta transcripción?")) {
      deleteMutation.mutate(id);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 text-primary animate-spin" />
      </div>
    );
  }

  if (isError) {
    return (
      <div className="card text-center py-12">
        <AlertCircle className="w-12 h-12 text-danger mx-auto mb-4" />
        <h2 className="text-2xl font-bold mb-2">Error</h2>
        <p className="text-muted">No se pudo cargar el historial.</p>
      </div>
    );
  }

  const transcriptions = data?.data || [];

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">Historial de Transcripciones</h1>
        <Link to="/" className="btn-primary">
          Nueva Transcripción
        </Link>
      </div>

      {transcriptions.length === 0 ? (
        <div className="card text-center py-16">
          <FileText className="w-16 h-16 text-gray-700 mx-auto mb-4" />
          <h2 className="text-xl font-semibold mb-2">No hay transcripciones</h2>
          <p className="text-muted mb-6">Aún no has procesado ningún video.</p>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {transcriptions.map((item) => (
            <Link
              key={item.id}
              to={`/transcription/${item.id}`}
              className="card hover:border-gray-600 transition-colors group flex flex-col h-full"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="flex items-center gap-2">
                  <StatusIcon status={item.status} />
                  <span className="text-sm font-medium text-muted">
                    {new Date(item.created_at).toLocaleDateString()}
                  </span>
                </div>
                <button
                  onClick={(e) => handleDelete(e, item.id)}
                  className="p-2 text-gray-600 hover:text-danger hover:bg-danger/10 rounded-lg transition-colors opacity-0 group-hover:opacity-100"
                  title="Eliminar"
                >
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>

              <h3
                className="font-bold text-lg mb-2 line-clamp-2"
                title={item.original_filename}
              >
                {item.original_filename}
              </h3>

              <div className="mt-auto pt-4 flex items-center justify-between text-sm text-gray-500 border-t border-gray-800">
                <span className="flex items-center gap-1">
                  <Clock className="w-4 h-4" />
                  {item.duration_seconds
                    ? `${Math.round(item.duration_seconds / 60)} min`
                    : "--"}
                </span>
                <span className="uppercase">
                  {item.detected_language || "Auto"}
                </span>
              </div>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
};
