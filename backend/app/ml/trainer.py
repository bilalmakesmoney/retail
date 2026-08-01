from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
# pyrefly: ignore [missing-import]
from xgboost import XGBRegressor

MIN_HISTORY_DAYS = 7


def train_model(features, target):
    feature_columns = [
        "day_of_week",
        "month",
        "day_of_month",
        "lag_1",
        "lag_7",
        "rolling_mean_7",
        "rolling_std_7",
    ]

    X = features[feature_columns].fillna(0)

    y = target

    if len(X) < MIN_HISTORY_DAYS:
        return None, 0.0

    if len(X) >= 14:

        X_train, X_test, y_train, y_test = train_test_split(
            X,
            y,
            test_size=0.2,
            shuffle=False,
        )

    else:

        X_train = X
        X_test = X

        y_train = y
        y_test = y

    model = XGBRegressor(
        n_estimators=50,
        max_depth=4,
        learning_rate=0.1,
        objective="reg:squarederror",
        random_state=42,
    )

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    mae = mean_absolute_error(y_test, predictions)

    average = max(float(y.mean()), 1.0)

    confidence = max(
        0,
        min(
            100,
            100 - (mae / average * 100),
        ),
    )

    return model, confidence