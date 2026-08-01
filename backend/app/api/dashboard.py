# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends
# pyrefly: ignore [missing-import]
from sqlalchemy.orm import Session
# pyrefly: ignore [missing-import]
from sqlalchemy import func

# pyrefly: ignore [missing-import]
from app.database.database import get_db
# pyrefly: ignore [missing-import]
from app.database.models import PredictionRecord

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"],
)


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    predictions = db.query(PredictionRecord).all()

    if not predictions:
        return {
            "total_products": 0,
            "total_order_units": 0,
            "high_risk_products": 0,
            "average_confidence": 0,
        }

    total_products = len(predictions)

    total_order_units = sum(
        p.recommended_order for p in predictions
    )

    high_risk = len(
        [
            p
            for p in predictions
            if getattr(p, "severity", "") == "High"
        ]
    )

    avg_confidence = round(
        sum(p.confidence for p in predictions) / total_products,
        2,
    )

    return {
        "total_products": total_products,
        "total_order_units": total_order_units,
        "high_risk_products": high_risk,
        "average_confidence": avg_confidence,
    }


@router.get("/alerts")
def alerts(db: Session = Depends(get_db)):

    predictions = (
        db.query(PredictionRecord)
        .order_by(PredictionRecord.recommended_order.desc())
        .all()
    )

    alerts = []

    for p in predictions:

        if p.recommended_order > 50:

            alerts.append(
                {
                    "product": p.product_name,
                    "message": f"Urgent reorder required ({p.recommended_order} units)",
                }
            )

    return alerts


@router.get("/top-products")
def top_products(db: Session = Depends(get_db)):

    products = (
        db.query(PredictionRecord)
        .order_by(PredictionRecord.predicted_demand.desc())
        .limit(5)
        .all()
    )

    return [
        {
            "product": p.product_name,
            "predicted_demand": p.predicted_demand,
            "recommended_order": p.recommended_order,
            "confidence": p.confidence,
        }
        for p in products
    ]