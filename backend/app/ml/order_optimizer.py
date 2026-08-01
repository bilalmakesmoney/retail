import math

SAFETY_BUFFER = 1.15


def calculate_order(
    predicted_demand: float,
    current_stock: int,
    reorder_point: int | None = None,
):

    target = math.ceil(predicted_demand * SAFETY_BUFFER)

    if reorder_point is not None:
        target = max(target, reorder_point)

    return max(0, target - current_stock)