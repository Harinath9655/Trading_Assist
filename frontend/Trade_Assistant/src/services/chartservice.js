
import api from "./api";

export async function getChartData(symbol) {
  const response = await api.get(
    `/chart/${encodeURIComponent(symbol)}`
  );

  return response.data;
}
