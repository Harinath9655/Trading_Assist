import api from "./api";

export async function getPortfolio() {
  const response = await api.get("/portfolio");
  return response.data;
}

export async function addHolding(symbol, quantity, buyPrice) {
  const response = await api.post("/portfolio", {
    symbol,
    quantity: Number(quantity),
    buy_price: Number(buyPrice),
  });
  return response.data;
}

export async function deleteHolding(id) {
  const response = await api.delete(`/portfolio/${id}`);
  return response.data;
}
