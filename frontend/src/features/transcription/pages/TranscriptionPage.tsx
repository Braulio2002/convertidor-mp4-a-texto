import { useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Loader2, AlertCircle, Edit2, Save, Download } from "lucide-react";
import {
  getTranscription,
  updateTranscriptionText,
  type Transcription,
} from "../services/transcriptionService";
import { exportTranscription } from "../../export/services/exportService";

const statusMessages = {
  PENDING: "En cola...",
  EXTRACTING: "Extrayendo audio...",
  TRANSCRIBING: "Generando transcripción...",
  COMPLETED: "Completado",
  ERROR: "Error",
};

const processingStatuses: Transcription["status"][] = [
  "PENDING",
  "EXTRACTING",
  "TRANSCRIBING",
];

const isProcessingStatus = (status: Transcription["status"]) =>
  processingStatuses.includes(status);

const normalizeProgress = (progress: number | null | undefined) => {
  if (typeof progress !== "number" || !Number.isFinite(progress)) {
    return 0;
  }
  return Math.min(Math.max(progress, 0), 100);
};

const getVisibleProgress = (transcription: Transcription) => {
  const progress = normalizeProgress(transcription.progress);

  if (transcription.status === "COMPLETED") {
    return 100;
  }

  if (transcription.status === "TRANSCRIBING") {
    return Math.max(progress, 5);
  }

  if (transcription.status === "EXTRACTING") {
    return Math.max(progress, 1);
  }

  return progress;
};

const StatusIndicator = ({
  status,
  isProcessing,
}: {
  status: string;
  isProcessing: boolean;
}) => {
  if (isProcessing) {
    return <Loader2 className="w-5 h-5 text-primary animate-spin" />;
  }
  if (status === "COMPLETED") {
    return <div className="w-3 h-3 bg-secondary rounded-full" />;
  }
  return <AlertCircle className="w-5 h-5 text-danger" />;
};

const TranscriptionContent = ({
  isEditing,
  showTimestamps,
  transcription,
  editedText,
  onTextChange,
}: {
  isEditing: boolean;
  showTimestamps: boolean;
  transcription: Transcription;
  editedText: string;
  onTextChange: (val: string) => void;
}) => {
  if (isEditing) {
    return (
      <textarea
        className="w-full h-full bg-gray-900 border border-gray-700 rounded-lg p-4 text-text resize-none focus:ring-1 focus:ring-primary focus:outline-none"
        value={editedText}
        onChange={(e) => onTextChange(e.target.value)}
      />
    );
  }

  if (showTimestamps && transcription.segments.length > 0) {
    return (
      <div className="space-y-4">
        {transcription.segments.map((seg) => (
          <div key={seg.id} className="flex gap-4 group">
            <span className="text-primary font-mono text-sm shrink-0 mt-1 opacity-70 group-hover:opacity-100 transition-opacity">
              {new Date(seg.start_time * 1000).toISOString().substring(11, 19)}
            </span>
            <p className="text-gray-300 leading-relaxed">{seg.text}</p>
          </div>
        ))}
      </div>
    );
  }

  return (
    <p className="text-gray-300 leading-relaxed whitespace-pre-wrap">
      {transcription.generated_text}
    </p>
  );
};

export const TranscriptionPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const transcriptionId = id ?? "";

  const [isEditing, setIsEditing] = useState(false);
  const [editedText, setEditedText] = useState("");
  const [showTimestamps, setShowTimestamps] = useState(true);

  const {
    data: transcription,
    isLoading,
    isError,
    error,
  } = useQuery<Transcription>({
    queryKey: ["transcription", transcriptionId],
    queryFn: () => getTranscription(transcriptionId),
    enabled: Boolean(id),
    refetchInterval: (query) => {
      const data = query.state.data;
      if (!data) return 1000;
      return isProcessingStatus(data.status) ? 1000 : false;
    },
    refetchIntervalInBackground: true,
    staleTime: 0,
  });

  const updateMutation = useMutation({
    mutationFn: (newText: string) =>
      updateTranscriptionText(transcriptionId, newText),
    onSuccess: () => {
      setIsEditing(false);
      queryClient.invalidateQueries({
        queryKey: ["transcription", transcriptionId],
      });
    },
  });

  if (!id) {
    return null;
  }

  // El estado se sincronizará al iniciar la edición

  const handleSave = () => {
    updateMutation.mutate(editedText);
  };

  const handleExport = async (format: "txt" | "srt" | "vtt") => {
    if (!transcription) return;
    try {
      await exportTranscription(
        transcription.id,
        format,
        transcription.original_filename,
      );
    } catch (err) {
      console.error("Error exporting", err);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loader2 className="w-8 h-8 text-primary animate-spin" />
      </div>
    );
  }

  if (isError || !transcription) {
    return (
      <div className="card text-center py-12">
        <AlertCircle className="w-12 h-12 text-danger mx-auto mb-4" />
        <h2 className="text-2xl font-bold mb-2">
          Error al cargar transcripción
        </h2>
        <p className="text-muted mb-6">
          {error?.message || "No se pudo encontrar la transcripción."}
        </p>
        <button className="btn-secondary" onClick={() => navigate("/history")}>
          Volver al Historial
        </button>
      </div>
    );
  }

  const isProcessing = isProcessingStatus(transcription.status);
  const visibleProgress = getVisibleProgress(transcription);

  return (
    <div className="space-y-6">
      <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold break-all">
            {transcription.original_filename}
          </h1>
          <div className="flex gap-4 text-muted mt-2 text-sm">
            <span>
              Idioma: {transcription.detected_language?.toUpperCase() || "Auto"}
            </span>
            <span>Modelo: {transcription.model_used}</span>
            <span>
              Fecha: {new Date(transcription.created_at).toLocaleDateString()}
            </span>
          </div>
        </div>

        <div className="flex items-center gap-3 bg-surface border border-gray-700 px-4 py-2 rounded-lg">
          <StatusIndicator
            status={transcription.status}
            isProcessing={isProcessing}
          />
          <span className="font-medium">
            {statusMessages[transcription.status]}
          </span>
        </div>
      </div>

      {transcription.status === "ERROR" && (
        <div className="p-4 bg-danger/20 border border-danger/50 rounded-lg">
          <p className="text-danger font-medium">
            Ocurrió un error durante el procesamiento:
          </p>
          <p className="text-danger/80 text-sm mt-1">
            {transcription.error_message}
          </p>
        </div>
      )}

      {isProcessing && (
        <div className="card bg-surface/50 border-primary/20">
          <div className="flex justify-between items-center mb-2">
            <span className="text-sm font-medium text-primary">
              {transcription.status === "TRANSCRIBING" 
                ? "Procesando audio con IA..." 
                : statusMessages[transcription.status]}
            </span>
            <span className="text-sm font-mono text-primary/80">
              {`${visibleProgress.toFixed(1)}%`}
            </span>
          </div>
          <div className="w-full bg-gray-800 rounded-full h-2 overflow-hidden border border-gray-700">
            <div 
              className={`h-full rounded-full transition-all duration-500 ease-out ${
                transcription.status === "TRANSCRIBING" ? "bg-primary shadow-[0_0_10px_rgba(var(--primary-rgb),0.5)]" : "bg-primary/30 animate-pulse"
              }`}
              style={{ width: `${visibleProgress}%` }}
            ></div>
          </div>
          <p className="text-xs text-muted mt-3 italic text-center">
            {transcription.status === "TRANSCRIBING" 
              ? "Analizando cada segmento del video. Por favor, no cierres esta ventana."
              : "Extrayendo pistas de audio para comenzar la transcripción..."}
          </p>
        </div>
      )}

      {transcription.status === "COMPLETED" && (
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="lg:col-span-3 card flex flex-col h-[600px]">
            <div className="flex justify-between items-center mb-4 pb-4 border-b border-gray-700">
              <h2 className="text-lg font-bold flex items-center gap-2">
                Texto Generado
              </h2>
              <div className="flex gap-2">
                {isEditing ? (
                  <button
                    className="btn-primary flex items-center gap-2 text-sm"
                    onClick={handleSave}
                    disabled={updateMutation.isPending}
                  >
                    {updateMutation.isPending ? (
                      <Loader2 className="w-4 h-4 animate-spin" />
                    ) : (
                      <Save className="w-4 h-4" />
                    )}
                    Guardar
                  </button>
                ) : (
                  <button
                    className="btn-secondary flex items-center gap-2 text-sm"
                    onClick={() => {
                      setEditedText(transcription?.generated_text || "");
                      setIsEditing(true);
                    }}
                  >
                    <Edit2 className="w-4 h-4" /> Editar
                  </button>
                )}
              </div>
            </div>

            <div className="flex-1 overflow-y-auto pr-2">
              <TranscriptionContent
                isEditing={isEditing}
                showTimestamps={showTimestamps}
                transcription={transcription}
                editedText={editedText}
                onTextChange={setEditedText}
              />
            </div>
          </div>

          <div className="space-y-4">
            <div className="card">
              <h3 className="font-bold mb-4">Exportar</h3>
              <div className="space-y-2">
                <button
                  onClick={() => handleExport("txt")}
                  className="w-full btn-secondary flex items-center justify-between group"
                >
                  Texto plano (.txt){" "}
                  <Download className="w-4 h-4 text-muted group-hover:text-white" />
                </button>
                <button
                  onClick={() => handleExport("srt")}
                  className="w-full btn-secondary flex items-center justify-between group"
                >
                  Subtítulos (.srt){" "}
                  <Download className="w-4 h-4 text-muted group-hover:text-white" />
                </button>
                <button
                  onClick={() => handleExport("vtt")}
                  className="w-full btn-secondary flex items-center justify-between group"
                >
                  Subtítulos (.vtt){" "}
                  <Download className="w-4 h-4 text-muted group-hover:text-white" />
                </button>
              </div>
            </div>

            <div className="card">
              <h3 className="font-bold mb-4">Opciones de vista</h3>
              <label className="flex items-center gap-3 cursor-pointer">
                <input
                  type="checkbox"
                  checked={showTimestamps}
                  onChange={(e) => setShowTimestamps(e.target.checked)}
                  disabled={isEditing}
                  className="w-4 h-4 rounded bg-gray-900 border-gray-700 text-primary focus:ring-primary"
                />
                <span
                  className={`text-sm ${isEditing ? "text-gray-600" : "text-gray-300"}`}
                >
                  Mostrar marcas de tiempo
                </span>
              </label>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
