"""Log the model comparison to MLflow, with a hash of the training data."""
import hashlib
import mlflow
import pandas as pd
from evaluate import DATA, evaluate

mlflow.set_tracking_uri("sqlite:///mlflow.db")
mlflow.set_experiment("denguesense-monthly")
digest = hashlib.sha256(DATA.read_bytes()).hexdigest()
for name, m in evaluate(pd.read_csv(DATA)).iterrows():
    with mlflow.start_run(run_name=name):
        mlflow.log_params({"model": name, "test_months": 6, "data_sha256": digest})
        mlflow.log_metrics({"mae": m.MAE, "rmse": m.RMSE})
print("Logged. View with: mlflow ui --backend-store-uri sqlite:///mlflow.db")
