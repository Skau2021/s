from __future__ import annotations

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

import pandas as pd


def train_and_evaluate(
    X: pd.DataFrame,
    y: pd.Series,
    test_size: float = 0.2,
    random_state: int = 42,
    n_estimators: int = 100,
    max_depth: int = 10,
) -> tuple[RandomForestClassifier, pd.DataFrame, pd.Series]:
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, shuffle=False
    )

    model = RandomForestClassifier(
        n_estimators=n_estimators,
        random_state=random_state,
        max_depth=max_depth,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print("--- RESULTADOS DO MODELO ---")
    print(f"Acurácia Geral: {accuracy_score(y_test, y_pred):.2%}\n")
    print("Relatório de Classificação:")
    print(classification_report(y_test, y_pred, digits=4))
    print("Matriz de Confusão:")
    print(confusion_matrix(y_test, y_pred))

    return model, X_test, y_test


def predict_next_candle(model: RandomForestClassifier, X: pd.DataFrame) -> str:
    last_row = X.tail(1)
    prediction = model.predict(last_row)[0]
    return "ALTA (COMPRA)" if prediction == 1 else "BAIXA (VENDA)"
