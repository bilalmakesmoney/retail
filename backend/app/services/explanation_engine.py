from datetime import date


class ExplanationEngine:

    @staticmethod
    def generate(
        predicted_demand: float,
        current_stock: int,
        confidence: float,
        history,
    ):

        reasons = []

        recent_sales = history.tail(7)

        average_sales = recent_sales.mean()

        latest_sale = recent_sales.iloc[-1]

        # Demand trend
        if latest_sale > average_sales:
            reasons.append(
                "Recent sales have been increasing over the last few days."
            )
        elif latest_sale < average_sales:
            reasons.append(
                "Recent sales have been slightly lower than average."
            )
        else:
            reasons.append(
                "Sales have remained relatively stable."
            )

        # Weekend
        tomorrow = date.today().weekday()

        if tomorrow >= 4:
            reasons.append(
                "Demand is expected to rise due to the upcoming weekend."
            )

        # Inventory
        if current_stock < predicted_demand:
            reasons.append(
                "Current inventory is lower than predicted demand."
            )
        else:
            reasons.append(
                "Current inventory is sufficient for expected demand."
            )

        # Confidence
        if confidence >= 90:
            reasons.append(
                "The model has very high confidence in this prediction."
            )
        elif confidence >= 75:
            reasons.append(
                "The prediction has good confidence."
            )
        else:
            reasons.append(
                "Prediction confidence is moderate because of limited historical data."
            )

        return " ".join(reasons)