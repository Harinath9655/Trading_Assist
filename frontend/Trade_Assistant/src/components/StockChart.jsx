
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Legend,
  Tooltip,
  Title,
} from "chart.js";

import { Line } from "react-chartjs-2";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Legend,
  Tooltip,
  Title
);

function StockChart({ chartData }) {

  if (
    !chartData ||
    !Array.isArray(chartData.dates) ||
    !Array.isArray(chartData.close) ||
    chartData.dates.length === 0
  ) {
    return (
      <p className="text-sm text-center py-10 text-[var(--muted-text)]">
        Chart data is unavailable.
      </p>
    );
  }

  const data = {
    labels: chartData.dates,

    datasets: [
      {
        label: "Closing Price",
        data: chartData.close,
        borderColor: "#3B82F6",
        backgroundColor: "rgba(59,130,246,0.1)",
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 5,
        tension: 0.3,
      },
      {
        label: "SMA 20",
        data: chartData.sma20 || [],
        borderColor: "#10B981",
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
        spanGaps: true,
        tension: 0.3,
      },
      {
        label: "SMA 50",
        data: chartData.sma50 || [],
        borderColor: "#F59E0B",
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
        spanGaps: true,
        tension: 0.3,
      },
    ],
  };

  const options = {
    responsive: true,
    maintainAspectRatio: false,

    interaction: {
      mode: "index",
      intersect: false,
    },

    plugins: {
      legend: {
        display: true,
        position: "top",
        labels: {
          usePointStyle: true,
          padding: 20,
        },
      },

      title: {
        display: true,
        text: "Stock Price and Moving Averages",
      },

      tooltip: {
        callbacks: {
          label: (context) => {
            const value = context.parsed.y;

            return `${context.dataset.label}: ₹${
              Number(value).toLocaleString("en-IN", {
                maximumFractionDigits: 2,
              })
            }`;
          },
        },
      },
    },

    scales: {
      x: {
        title: {
          display: true,
          text: "Trading Date",
        },

        ticks: {
          maxTicksLimit: 8,
          maxRotation: 0,
        },

        grid: {
          display: false,
        },
      },

      y: {
        title: {
          display: true,
          text: "Price (₹)",
        },

        ticks: {
          callback: (value) =>
            `₹${Number(value).toLocaleString("en-IN")}`,
        },
      },
    },
  };

  return (
    <div className="w-full h-[350px] sm:h-[420px]">
      <Line data={data} options={options} />
    </div>
  );
}

export default StockChart;
