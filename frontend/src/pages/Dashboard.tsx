import { useEffect, useState } from "react";
import MetricBox from "../components/MetricBox";
import ChatBox from "../components/ChatBox";
import { useLanguage } from "../contexts/LanguageContext";
import { api } from "../api/client";
import { Bar } from "react-chartjs-2";
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement } from "chart.js";

ChartJS.register(CategoryScale, LinearScale, BarElement);

interface Stats {
  total_tickets: number;
  auto_resolved_count: number;
  avg_response_time: number;
  wrong_routing_count: number;
  lang_distribution: Record<string, number>;
}

const Dashboard = () => {
  const { t } = useLanguage();
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    api.get("/monitor/stats").then((res) => setStats(res.data));
  }, []);

  const chartData = stats
    ? {
        labels: Object.keys(stats.lang_distribution),
        datasets: [
          {
            label: "Languages",
            data: Object.values(stats.lang_distribution),
            backgroundColor: "#3b82f6",
          },
        ],
      }
    : undefined;

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold">{t("dashboard.title")}</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
        <MetricBox label={t("dashboard.total_tickets")} value={stats?.total_tickets ?? "..."} />
        <MetricBox label={t("dashboard.auto_resolved")} value={stats?.auto_resolved_count ?? "..."} />
        <MetricBox label={t("dashboard.avg_response")} value={stats?.avg_response_time.toFixed(2) ?? "..."} />
        <MetricBox label={t("dashboard.wrong_routing")} value={stats?.wrong_routing_count ?? "..."} />
      </div>
      {chartData && (
        <div className="bg-white p-4 border rounded shadow-sm">
          <Bar data={chartData} />
        </div>
      )}
      <ChatBox />
    </div>
  );
};

export default Dashboard;




