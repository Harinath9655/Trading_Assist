import api from "./api";

export async function getRecommendation(symbol) {
  const response = await api.get(`/recommendation/${symbol}`);
  return response.data;
}