import { BrowserRouter, Routes, Route } from "react-router-dom";
import { QueryProvider } from "./app/providers/QueryProvider";
import { MainLayout } from "./layouts/MainLayout";
import { UploadPage } from "./features/upload-video/pages/UploadPage";
import { TranscriptionPage } from "./features/transcription/pages/TranscriptionPage";
import { HistoryPage } from "./features/history/pages/HistoryPage";

function App() {
  return (
    <QueryProvider>
      <BrowserRouter>
        <Routes>
          <Route element={<MainLayout />}>
            <Route path="/" element={<UploadPage />} />
            <Route path="/transcription/:id" element={<TranscriptionPage />} />
            <Route path="/history" element={<HistoryPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryProvider>
  );
}

export default App;
