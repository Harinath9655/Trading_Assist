import api from "./api";

export async function getMarketData() {
  const response = await api.get("/market");
  return response.data;
}