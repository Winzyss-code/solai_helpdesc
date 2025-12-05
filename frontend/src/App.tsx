import { Navigate, Route, Routes, Link } from "react-router-dom";
import { LanguageProvider, useLanguage } from "./contexts/LanguageContext";
import Dashboard from "./pages/Dashboard";
import TicketsList from "./pages/TicketsList";
import TicketView from "./pages/TicketView";
import KBManager from "./pages/KBManager";
import Settings from "./pages/Settings";
import Login from "./pages/Login";
import LanguageSwitcher from "./components/LanguageSwitcher";

const AppContent = () => {
  const { t } = useLanguage();

  return (
    <div className="min-h-screen">
      <header className="bg-white shadow">
        <div className="mx-auto max-w-6xl px-4 py-4 flex items-center justify-between">
          <Link to="/" className="text-xl font-bold text-blue-600">
            AI Help Desk
          </Link>
          <div className="flex items-center space-x-4">
            <nav className="space-x-4 text-sm">
              <Link to="/dashboard">{t("nav.dashboard")}</Link>
              <Link to="/tickets">{t("nav.tickets")}</Link>
              <Link to="/kb">{t("nav.kb")}</Link>
              <Link to="/settings">{t("nav.settings")}</Link>
            </nav>
            <LanguageSwitcher />
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl p-4">
        <Routes>
          <Route path="/" element={<Navigate to="/dashboard" />} />
          <Route path="/login" element={<Login />} />
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/tickets" element={<TicketsList />} />
          <Route path="/tickets/:id" element={<TicketView />} />
          <Route path="/kb" element={<KBManager />} />
          <Route path="/settings" element={<Settings />} />
        </Routes>
      </main>
    </div>
  );
};

const App = () => {
  return (
    <LanguageProvider>
      <AppContent />
    </LanguageProvider>
  );
};

export default App;




