import io
import pandas as pd
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from app.core import model_config
from app.schema import house_features

app = FastAPI()

@app.get("/")
def home():
    return {
        "message": "California house prediction api",
        "status": "running",
        "endpoint": "send POST request to /predict"
    }

@app.get("/health")
def health():
    return {
        "status": "running",
        "model": "RandomForestRegressor",
        "features": model_config.features,
        "avg_error": "$32,800"
    }

@app.post("/predict")
def predict(house: house_features.HouseFeatures):
    try:
        input_data = pd.DataFrame([{
            "MedInc": house.MedInc,
            "HouseAge": house.HouseAge,
            "AveRooms": house.AveRooms,
            "AveBedrms": house.AveBedrms,
            "Population": house.Population,
            "AveOccup": house.AveOccup,
            "Latitude": house.Latitude,
            "Longitude": house.Longitude
        }])

        predicted = model_config.model.predict(input_data)[0]

        price_usd = predicted * 100000

        return {
            "predicted_price": f"${price_usd:,.0f}",
            "predicted_price_short": f"${predicted:.2f} hundred thousands",
            "confidence_range": f"${price_usd - 39000:,.0f} to ${price_usd + 39000:,.0f}"
        }
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )
    

@app.post("/predict-file")
async def predict_file(file: UploadFile=File(...)):

    if not file.filename.endswith(".csv"):
        raise HTTPException(
            status_code= 400,
            detail="Please upload a CSV File only"
        )
    
    contents = await file.read()

    df = pd.read_csv(io.BytesIO(contents))

    required_columns = [
        "MedInc",
        "HouseAge",
        "AveRooms",
        "AveBedrms",
        "Population",
        "AveOccup",
        "Latitude",
        "Longitude"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing_columns:
        raise HTTPException(
            status_code=400,
            detail=f"These columns are missing from your file{missing_columns}"
        )
    
    if len(df) == 0:
        raise HTTPException(
            status_code=400,
            detail="The upload file has no data rows"
        )
    
    try:
        predictions = model_config.model.predict(df[required_columns])
        
        df["predicted_columns_usd"] = predictions * 100000
        
        df["predicted_columns_usd"] = df["predicted_columns_usd"].apply(
            lambda x: f"${x:,.0f}"
        )
        
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)
        csv_buffer.seek(0)
        
        return StreamingResponse(
            csv_buffer,
            media_type="text/csv",
            headers={
                "Content-Disposition": "attachment; filename=predictions.csv"
            }
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )
    