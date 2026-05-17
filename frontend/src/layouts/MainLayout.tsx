import { Outlet, Link } from "react-router-dom";
import { FileVideo, History } from "lucide-react";

export const MainLayout = () => {
  return (
    <div className="min-h-screen bg-background text-text flex flex-col">
      <header className="border-b border-gray-800 bg-surface">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <FileVideo className="text-primary w-6 h-6" />
            <span className="text-xl font-bold tracking-tight">
              Transcriber
            </span>
          </div>
          <nav className="flex gap-4">
            <Link
              to="/"
              className="text-muted hover:text-white transition-colors flex items-center gap-2"
            >
              <FileVideo className="w-4 h-4" />
              Nueva
            </Link>
            <Link
              to="/history"
              className="text-muted hover:text-white transition-colors flex items-center gap-2"
            >
              <History className="w-4 h-4" />
              Historial
            </Link>
          </nav>
        </div>
      </header>

      <main className="flex-1 w-full max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Outlet />
      </main>

      <footer className="border-t border-gray-800 bg-surface py-6 text-center text-muted text-sm">
        <p>Procesamiento 100% Local • Open Source AI</p>
      </footer>
    </div>
  );
};
