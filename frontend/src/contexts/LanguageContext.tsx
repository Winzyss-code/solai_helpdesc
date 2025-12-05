import { createContext, useContext, useState, ReactNode } from "react";

type Language = "en" | "ru" | "kk";

interface LanguageContextType {
  language: Language;
  setLanguage: (lang: Language) => void;
  t: (key: string) => string;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

const translations: Record<Language, Record<string, string>> = {
  en: {
    // Navigation
    "nav.dashboard": "Dashboard",
    "nav.tickets": "Tickets",
    "nav.kb": "KB",
    "nav.settings": "Settings",
    "nav.login": "Login",
    "nav.logout": "Logout",
    
    // Common
    "common.loading": "Loading...",
    "common.error": "Error",
    "common.save": "Save",
    "common.cancel": "Cancel",
    "common.delete": "Delete",
    "common.edit": "Edit",
    "common.create": "Create",
    "common.search": "Search",
    
    // Dashboard
    "dashboard.title": "Dashboard",
    "dashboard.total_tickets": "Total tickets",
    "dashboard.auto_resolved": "Auto-resolved",
    "dashboard.avg_response": "Avg response (s)",
    "dashboard.wrong_routing": "Wrong routing",
    
    // Tickets
    "tickets.title": "Tickets",
    "tickets.create": "Create Ticket",
    "tickets.status": "Status",
    "tickets.priority": "Priority",
    "tickets.category": "Category",
    "tickets.department": "Department",
    
    // Language names
    "lang.en": "English",
    "lang.ru": "Русский",
    "lang.kk": "Қазақша",
  },
  ru: {
    // Navigation
    "nav.dashboard": "Панель управления",
    "nav.tickets": "Заявки",
    "nav.kb": "База знаний",
    "nav.settings": "Настройки",
    "nav.login": "Вход",
    "nav.logout": "Выход",
    
    // Common
    "common.loading": "Загрузка...",
    "common.error": "Ошибка",
    "common.save": "Сохранить",
    "common.cancel": "Отмена",
    "common.delete": "Удалить",
    "common.edit": "Редактировать",
    "common.create": "Создать",
    "common.search": "Поиск",
    
    // Dashboard
    "dashboard.title": "Панель управления",
    "dashboard.total_tickets": "Всего заявок",
    "dashboard.auto_resolved": "Авто-решено",
    "dashboard.avg_response": "Среднее время (с)",
    "dashboard.wrong_routing": "Неправильная маршрутизация",
    
    // Tickets
    "tickets.title": "Заявки",
    "tickets.create": "Создать заявку",
    "tickets.status": "Статус",
    "tickets.priority": "Приоритет",
    "tickets.category": "Категория",
    "tickets.department": "Отдел",
    
    // Language names
    "lang.en": "English",
    "lang.ru": "Русский",
    "lang.kk": "Қазақша",
  },
  kk: {
    // Navigation
    "nav.dashboard": "Басқару панелі",
    "nav.tickets": "Тікелдер",
    "nav.kb": "Білім базасы",
    "nav.settings": "Баптаулар",
    "nav.login": "Кіру",
    "nav.logout": "Шығу",
    
    // Common
    "common.loading": "Жүктелуде...",
    "common.error": "Қате",
    "common.save": "Сақтау",
    "common.cancel": "Болдырмау",
    "common.delete": "Жою",
    "common.edit": "Өңдеу",
    "common.create": "Жасау",
    "common.search": "Іздеу",
    
    // Dashboard
    "dashboard.title": "Басқару панелі",
    "dashboard.total_tickets": "Барлық тікелдер",
    "dashboard.auto_resolved": "Автоматты шешілген",
    "dashboard.avg_response": "Орташа уақыт (с)",
    "dashboard.wrong_routing": "Дұрыс емес бағыттау",
    
    // Tickets
    "tickets.title": "Тікелдер",
    "tickets.create": "Тікел жасау",
    "tickets.status": "Мәртебе",
    "tickets.priority": "Басымдық",
    "tickets.category": "Категория",
    "tickets.department": "Бөлім",
    
    // Language names
    "lang.en": "English",
    "lang.ru": "Русский",
    "lang.kk": "Қазақша",
  },
};

export const LanguageProvider = ({ children }: { children: ReactNode }) => {
  const [language, setLanguageState] = useState<Language>(() => {
    const saved = localStorage.getItem("language");
    return (saved as Language) || "en";
  });

  const setLanguage = (lang: Language) => {
    setLanguageState(lang);
    localStorage.setItem("language", lang);
  };

  const t = (key: string): string => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, setLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

export const useLanguage = () => {
  const context = useContext(LanguageContext);
  if (!context) {
    throw new Error("useLanguage must be used within LanguageProvider");
  }
  return context;
};

