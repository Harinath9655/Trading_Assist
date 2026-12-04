import api from "./api";

export async function getCompanyNews(companyName) {
  const response = await api.get(`/news/${encodeURIComponent(companyName)}`);
  return response.data;
}
