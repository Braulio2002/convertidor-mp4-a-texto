import { api } from "@/shared/services/api";

export type AIModel = "tiny" | "base" | "small" | "medium" | "large";

export const uploadVideo = async (
  file: File,
  modelUsed: AIModel,
): Promise<string> => {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("model_used", modelUsed);

  const response = await api.post("/transcriptions/upload", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });

  return response.data.id;
};
