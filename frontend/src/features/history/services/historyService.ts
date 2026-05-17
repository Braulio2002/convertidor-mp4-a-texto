import { api } from "@/shared/services/api";
import type { Transcription } from "../../transcription/services/transcriptionService";

export interface PaginatedResponse<T> {
  data: T[];
  meta: {
    total: number;
    page: number;
    page_size: number;
  };
}

export const getHistory = async (
  page: number = 1,
): Promise<PaginatedResponse<Transcription>> => {
  const response = await api.get(`/transcriptions?page=${page}&page_size=20`);
  return response as unknown as PaginatedResponse<Transcription>;
};

export const deleteTranscription = async (id: string): Promise<void> => {
  await api.delete(`/transcriptions/${id}`);
};
