import {
  BarElement,
  CategoryScale,
  Chart as ChartJS,
  Legend,
  LinearScale,
  LineElement,
  PointElement,
  Tooltip,
} from "chart.js";
import { Bar, Line } from "react-chartjs-2";

ChartJS.register(BarElement, CategoryScale, LinearScale, LineElement, PointElement, Tooltip, Legend);

function cssVar(name: string): string {
  return getComputedStyle(document.documentElement).getPropertyValue(name).trim();
}

export interface Series {
  label: string;
  data: (number | null)[];
  slot: 1 | 2 | 3;
}

function baseOptions(stacked: boolean, horizontal = false, legend = true) {
  const text = cssVar("--text-secondary");
  const grid = cssVar("--border");
  return {
    responsive: true,
    maintainAspectRatio: false,
    indexAxis: horizontal ? ("y" as const) : ("x" as const),
    interaction: { mode: "index" as const, intersect: false },
    plugins: {
      legend: { display: legend, position: "top" as const, align: "start" as const, labels: { color: text, boxWidth: 10, boxHeight: 10, useBorderRadius: true, borderRadius: 3 } },
      tooltip: { enabled: true },
    },
    scales: {
      x: { stacked, ticks: { color: text, precision: 0 }, grid: { display: horizontal, color: grid }, border: { color: grid } },
      y: { stacked, beginAtZero: true, ticks: { color: text, precision: 0 }, grid: { display: !horizontal, color: grid }, border: { display: false } },
    },
  };
}

/** Bars with a table view underneath, so values never rely on colour alone. */
export function BarChart({ labels, series, height = 220, horizontal = false, tableLabel = "Show as table" }: { labels: string[]; series: Series[]; height?: number; horizontal?: boolean; tableLabel?: string }) {
  const surface = cssVar("--surface-1");
  const data = {
    labels,
    datasets: series.map((s) => ({
      label: s.label,
      data: s.data,
      backgroundColor: cssVar(`--series-${s.slot}`),
      borderColor: surface,
      borderWidth: 2,
      borderRadius: 4,
      borderSkipped: "start" as const,
      maxBarThickness: 28,
    })),
  };
  return (
    <>
      <div style={{ height }}>
        <Bar data={data} options={baseOptions(false, horizontal, series.length > 1)} />
      </div>
      <DataTable labels={labels} series={series} summary={tableLabel} />
    </>
  );
}

export function LineChart({ labels, series, height = 220, yMax }: { labels: string[]; series: Series[]; height?: number; yMax?: number }) {
  const surface = cssVar("--surface-1");
  const data = {
    labels,
    datasets: series.map((s) => ({
      label: s.label,
      data: s.data,
      borderColor: cssVar(`--series-${s.slot}`),
      backgroundColor: cssVar(`--series-${s.slot}`),
      pointBorderColor: surface,
      pointBorderWidth: 2,
      pointRadius: 5,
      borderWidth: 2,
      tension: 0,
      spanGaps: true,
    })),
  };
  const opts = baseOptions(false, false, series.length > 1);
  if (yMax) (opts.scales.y as Record<string, unknown>).max = yMax;
  return (
    <>
      <div style={{ height }}>
        <Line data={data} options={opts} />
      </div>
      <DataTable labels={labels} series={series} summary="Show as table" />
    </>
  );
}

function DataTable({ labels, series, summary }: { labels: string[]; series: Series[]; summary: string }) {
  return (
    <details>
      <summary>{summary}</summary>
      <table className="data">
        <thead>
          <tr>
            <th></th>
            {series.map((s) => (
              <th key={s.label} className="num">
                {s.label}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {labels.map((l, i) => (
            <tr key={l + i}>
              <td>{l}</td>
              {series.map((s) => (
                <td key={s.label} className="num">
                  {s.data[i] ?? "–"}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </details>
  );
}
