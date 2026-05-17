import { api } from "@/shared/services/api";

export const exportTranscription = async (
  id: string,
  format: string,
  filename: string,
) => {
  const response = await api.get(
    `/transcriptions/${id}/export?format=${format}`,
    {
      responseType: "blob", // Importante para descargar archivos
    },
  );

  // Crear enlace de descarga temporal
  const url = globalThis.window.URL.createObjectURL(
    new Blob([response as unknown as BlobPart]),
  );
  const link = document.createElement("a");
  link.href = url;

  // Extraer nombre original sin extensión
  const baseName = filename.substring(0, filename.lastIndexOf(".")) || filename;
  link.setAttribute("download", `${baseName}.${format}`);

  document.body.appendChild(link);
  link.click();

  link.remove();
  globalThis.window.URL.revokeObjectURL(url);
};
