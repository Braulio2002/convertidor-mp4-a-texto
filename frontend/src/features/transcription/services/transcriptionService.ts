import { api } from "@/shared/services/api";

export interface Segment {
  id: string;
  start_time: number;
  end_time: number;
  text: string;
  order_index: number;
}

export interface Transcription {
  id: string;
  original_filename: string;
  file_size_bytes: number;
  duration_seconds: number | null;
  detected_language: string | null;
  model_used: string;
  status: "PENDING" | "EXTRACTING" | "TRANSCRIBING" | "COMPLETED" | "ERROR";
  generated_text: string | null;
  progress: number;
  error_message: string | null;
  created_at: string;
  updated_at: string;
  segments: Segment[];
}

export const getTranscription = async (id: string): Promise<Transcription> => {
  const response = await api.get(`/transcriptions/${id}`);
  return response.data;
};

export const updateTranscriptionText = async (
  id: string,
  text: string,
): Promise<void> => {
  await api.put(`/transcriptions/${id}/text`, { text });
};
