
import api from "./api";

export async function sendChatMessage(message) {
  try {
    const response = await api.post("/ai-chat", {
      message: message.trim()
    });

    return response.data;

  } catch (error) {
    console.error(
      "AI Chat API Error:",
      error.response?.data || error.message
    );

    throw new Error(
      error.response?.data?.detail ||
      "Unable to connect to AI Assistant. Please try again.",
      { cause: error }
    );
  }
}



// Confirm a pending paper trade
export const confirmTrade = async (confirmationId) => {
  const response = await api.post("/ai-chat/confirm-trade", {
    confirmation_id: confirmationId,
  });

  return response.data;
};

// Cancel a pending paper trade
export const cancelTrade = async (confirmationId) => {
  const response = await api.post("/ai-chat/cancel-trade", {
    confirmation_id: confirmationId,
  });

  return response.data;
};

