import { useCallback, useState } from "react";
import { useNavigate } from "react-router-dom";
import { AlertCircle, FileVideo, Loader2, UploadCloud } from "lucide-react";
import { uploadVideo, type AIModel } from "../services/uploadService";

const MAX_UPLOAD_SIZE_BYTES = 5 * 1024 * 1024 * 1024;
const MAX_UPLOAD_SIZE_LABEL = "5 GB";
const modelOptions: Array<{
  value: AIModel;
  label: string;
  description: string;
}> = [
  {
    value: "small",
    label: "Rápido",
    description: "Menor espera",
  },
  {
    value: "medium",
    label: "Balanceado",
    description: "Recomendado",
  },
  {
    value: "large",
    label: "Calidad",
    description: "Más preciso",
  },
];

const UploadZoneContent = ({
  isUploading,
  file,
  onFileChange,
  onCancel,
  onUpload,
  selectedModel,
  onModelChange,
}: {
  isUploading: boolean;
  file: File | null;
  onFileChange: (e: React.ChangeEvent<HTMLInputElement>) => void;
  onCancel: () => void;
  onUpload: () => void;
  selectedModel: AIModel;
  onModelChange: (model: AIModel) => void;
}) => {
  if (isUploading) {
    return (
      <div className="flex flex-col items-center justify-center py-8">
        <Loader2 className="mb-4 h-16 w-16 animate-spin text-primary" />
        <h3 className="text-xl font-semibold">Subiendo video...</h3>
        <p className="mt-2 text-muted">Por favor no cierres esta ventana.</p>
      </div>
    );
  }

  if (!file) {
    return (
      <>
        <UploadCloud className="mx-auto mb-4 h-16 w-16 text-muted" />
        <h3 className="mb-2 text-xl font-semibold">Arrastra tu MP4 aquí</h3>
        <p className="mb-6 text-muted">o haz clic para explorar tus archivos</p>

        <label className="btn-primary inline-flex cursor-pointer">
          <span>Seleccionar Archivo</span>
          <input
            type="file"
            className="hidden"
            accept="video/mp4,video/quicktime"
            onChange={onFileChange}
          />
        </label>
      </>
    );
  }

  return (
    <div className="py-6">
      <FileVideo className="mx-auto mb-4 h-16 w-16 text-primary" />
      <h3 className="mb-2 text-xl font-semibold">{file.name}</h3>
      <p className="mb-6 text-muted">
        {(file.size / (1024 * 1024)).toFixed(2)} MB
      </p>

      <div className="mx-auto mb-6 max-w-xl">
        <div className="grid grid-cols-3 overflow-hidden rounded-lg border border-gray-700 bg-gray-900">
          {modelOptions.map((option) => {
            const isSelected = option.value === selectedModel;

            return (
              <button
                key={option.value}
                className={`px-3 py-3 text-center transition-colors ${
                  isSelected
                    ? "bg-primary text-white"
                    : "text-gray-300 hover:bg-gray-800"
                }`}
                type="button"
                onClick={() => onModelChange(option.value)}
              >
                <span className="block text-sm font-semibold">
                  {option.label}
                </span>
                <span
                  className={`block text-xs ${
                    isSelected ? "text-white/80" : "text-muted"
                  }`}
                >
                  {option.description}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex justify-center gap-4">
        <button className="btn-secondary" type="button" onClick={onCancel}>
          Cancelar
        </button>
        <button className="btn-primary" type="button" onClick={onUpload}>
          Procesar Video
        </button>
      </div>
    </div>
  );
};

export const UploadPage = () => {
  const [isDragging, setIsDragging] = useState(false);
  const [file, setFile] = useState<File | null>(null);
  const [selectedModel, setSelectedModel] = useState<AIModel>("medium");
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const navigate = useNavigate();

  const onDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const onDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const validateFile = (selectedFile: File) => {
    setError(null);
    if (!selectedFile.type.startsWith("video/")) {
      setError("Por favor selecciona un archivo de video válido (MP4).");
      return false;
    }
    if (selectedFile.size > MAX_UPLOAD_SIZE_BYTES) {
      setError(`El archivo excede el límite de ${MAX_UPLOAD_SIZE_LABEL}.`);
      return false;
    }
    return true;
  };

  const onDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    if (e.dataTransfer.files && e.dataTransfer.files.length > 0) {
      const droppedFile = e.dataTransfer.files[0];
      if (validateFile(droppedFile)) {
        setFile(droppedFile);
      }
    }
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files.length > 0) {
      const selectedFile = e.target.files[0];
      if (validateFile(selectedFile)) {
        setFile(selectedFile);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) return;
    setIsUploading(true);
    setError(null);

    try {
      const transcriptionId = await uploadVideo(file, selectedModel);
      navigate(`/transcription/${transcriptionId}`);
    } catch (err: unknown) {
      console.error(err);
      const axiosError = err as {
        response?: { data?: { error?: { message?: string } } };
      };
      setError(
        axiosError.response?.data?.error?.message || "Error al subir el video.",
      );
      setIsUploading(false);
    }
  };

  return (
    <div className="mx-auto mt-10 max-w-2xl">
      <div className="mb-8 text-center">
        <h1 className="mb-2 text-3xl font-bold">Transcribe tus Videos a Texto</h1>
        <p className="text-lg text-muted">
          Impulsado por IA 100% Local. Rápido, privado y seguro.
        </p>
      </div>

      <div className="card">
        <section
          aria-label="Zona de carga de archivos"
          className={`rounded-xl border-2 border-dashed p-10 text-center transition-colors
            ${isDragging ? "border-primary bg-primary/10" : "border-gray-700 hover:border-gray-500"}
            ${isUploading ? "pointer-events-none opacity-50" : ""}
          `}
          onDragOver={onDragOver}
          onDragLeave={onDragLeave}
          onDrop={onDrop}
        >
          <UploadZoneContent
            isUploading={isUploading}
            file={file}
            onFileChange={handleFileChange}
            onCancel={() => setFile(null)}
            onUpload={handleUpload}
            selectedModel={selectedModel}
            onModelChange={setSelectedModel}
          />
        </section>

        {error && (
          <div className="mt-4 flex items-start gap-3 rounded-lg border border-danger/50 bg-danger/20 p-4">
            <AlertCircle className="mt-0.5 h-5 w-5 flex-shrink-0 text-danger" />
            <p className="text-danger">{error}</p>
          </div>
        )}
      </div>
    </div>
  );
};
