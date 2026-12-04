from fastapi import APIRouter

from ml.predictor import predict_trend

router = APIRouter()


@router.get("/predict/{symbol}")
def predict(symbol: str):
    return predict_trend(symbol)
