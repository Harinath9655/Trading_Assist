import api from "./api";

export async function getPrediction(symbol) {
  const response = await api.get(`/predict/${encodeURIComponent(symbol)}`);
  return response.data;
}
