from datetime import date, datetime, timedelta

import pandas as pd
# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, Query
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session

# pyrefly: ignore [missing-import]
from app.database.dependencies import get_db
# pyrefly: ignore [missing-import]
from app.database.models import PredictionRecord, SaleRecord
# pyrefly: ignore [missing-import]
from app.ml.predictor import run_predictions
# pyrefly: ignore [missing-import]
from app.schemas.prediction import (
    HealthResponse,
    PredictionHistoryItem,
    PredictionResponse,
    ProductPrediction,
)

router = APIRouter(
    prefix="/predictions",
    tags=["Predictions"],
)


def sales_to_dataframe(records: list[SaleRecord]) -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "sale_date": record.sale_date,
                "product_name": record.product_name,
                "sku": record.sku,
                "category": record.category,
                "quantity_sold": record.quantity_sold,
                "current_stock": record.current_stock,
                "unit_cost": record.unit_cost,
                "reorder_point": record.reorder_point,
            }
            for record in records
        ]
    )


@router.post(
    "",
    response_model=PredictionResponse,
)
def generate_predictions(
    db: Session = Depends(get_db),
    prediction_date: date | None = Query(
        default=None,
        description="Forecast date (defaults to tomorrow)",
    ),
):

    sales = db.query(SaleRecord).all()

    if not sales:

        raise HTTPException(
            status_code=404,
            detail="No sales data found. Upload a CSV first.",
        )

    target_date = prediction_date or (
        date.today() + timedelta(days=1)
    )

    dataframe = sales_to_dataframe(
        sales
    )

    predictions = run_predictions(
        dataframe,
        prediction_date=target_date,
    )

    batch_time = datetime.utcnow()

    for prediction in predictions:

        db.add(
            PredictionRecord(
                product_name=prediction["product_name"],
                sku=prediction["sku"],
                category=prediction["category"],
                predicted_demand=prediction["predicted_demand"],
                recommended_order=prediction["recommended_order"],
                current_stock=prediction["current_stock"],
                confidence=prediction["confidence"],
                prediction_date=target_date,
                created_at=batch_time,
            )
        )

    db.commit()

    return PredictionResponse(
        prediction_date=target_date,
        total_products=len(predictions),
        total_recommended_units=sum(
            item["recommended_order"]
            for item in predictions
        ),
        predictions=[
            ProductPrediction(**item)
            for item in predictions
        ],
    )


@router.get(
    "",
    response_model=PredictionResponse,
)
def latest_predictions(
    db: Session = Depends(get_db),
):

    latest = (
        db.query(PredictionRecord)
        .order_by(
            PredictionRecord.created_at.desc()
        )
        .first()
    )

    if latest is None:

        raise HTTPException(
            status_code=404,
            detail="No predictions found.",
        )

    batch = (
        db.query(PredictionRecord)
        .filter(
            PredictionRecord.prediction_date
            == latest.prediction_date
        )
        .filter(
            PredictionRecord.created_at
            == latest.created_at
        )
        .all()
    )

    predictions = [
        ProductPrediction(
            product_name=item.product_name,
            sku=item.sku,
            category=item.category,
            predicted_demand=item.predicted_demand,
            recommended_order=item.recommended_order,
            current_stock=item.current_stock,
            reorder_point=None,
            confidence=item.confidence,
            model_type="stored",
        )
        for item in batch
    ]

    return PredictionResponse(
        prediction_date=latest.prediction_date,
        total_products=len(predictions),
        total_recommended_units=sum(
            prediction.recommended_order
            for prediction in predictions
        ),
        predictions=predictions,
    )


@router.get(
    "/product/{product_name}",
    response_model=ProductPrediction,
)
def product_prediction(
    product_name: str,
    db: Session = Depends(get_db),
):

    sales = (
        db.query(SaleRecord)
        .filter(
            SaleRecord.product_name.ilike(
                f"%{product_name}%"
            )
        )
        .all()
    )

    if not sales:

        raise HTTPException(
            status_code=404,
            detail=f"No sales found for {product_name}",
        )

    exact_match = [
        sale
        for sale in sales
        if sale.product_name.lower()
        == product_name.lower()
    ]

    records = exact_match if exact_match else sales

    dataframe = sales_to_dataframe(
        records
    )

    predictions = run_predictions(
        dataframe
    )

    if not predictions:

        raise HTTPException(
            status_code=404,
            detail="Prediction failed.",
        )

    return ProductPrediction(
        **predictions[0]
    )


@router.get(
    "/history",
    response_model=list[PredictionHistoryItem],
)
def prediction_history(
    db: Session = Depends(get_db),
    limit: int = Query(
        default=50,
        ge=1,
        le=500,
    ),
):

    history = (
        db.query(PredictionRecord)
        .order_by(
            PredictionRecord.created_at.desc()
        )
        .limit(limit)
        .all()
    )

    return history


@router.get(
    "/health",
    response_model=HealthResponse,
)
def health(
    db: Session = Depends(get_db),
):

    sales_records = (
        db.query(SaleRecord)
        .count()
    )

    products = (
        db.query(
            SaleRecord.product_name
        )
        .distinct()
        .count()
    )

    return HealthResponse(
        status="healthy",
        sales_records=sales_records,
        products=products,
    )