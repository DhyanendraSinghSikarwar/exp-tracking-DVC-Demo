import pandas as pd
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.pipeline import Pipeline
from sklearn.metrics import classification_report
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score

import loguru
from dvclive import Live

loguru.logger.add("logs/{time}.log")

def download_dataset():
    data = load_iris()
    X, y = data.data, data.target

    df = pd.DataFrame(data.data, columns=data.feature_names)
    df['target'] = data.target
    df.to_csv('data/iris_dataset.csv', index=False)
    loguru.logger.info("Dataset saved to data/iris_dataset.csv")

download_dataset()



# Load dataset from CSV
df = pd.read_csv('data/iris_dataset.csv')
loguru.logger.info("Dataset loaded from data/iris_dataset.csv")
# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    df.drop('target', axis=1), df['target'], test_size=0.2, random_state=42, stratify=df['target']
)

n_estimators=100
random_state=42

# Create pipeline: scaling + classifier
pipeline = Pipeline([
    ('scaler', StandardScaler()),
    ('rf', RandomForestClassifier(
        n_estimators=n_estimators, 
        random_state=random_state
    ))
])

# Train model
pipeline.fit(X_train, y_train)
loguru.logger.info("Model trained with RandomForestClassifier")
# Predictions
y_pred = pipeline.predict(X_test)

with Live(save_dvc_exp=True) as live:
    live.log_metric("accuracy", pipeline.score(X_test, y_test))
    live.log_metric("precision", precision_score(y_test, y_pred, average='weighted'))
    live.log_metric("recall", recall_score(y_test, y_pred, average='weighted'))
    live.log_metric("f1_score", f1_score(y_test, y_pred, average='weighted'))
    live.log_param("n_estimators", n_estimators)
    live.log_param("random_state", random_state)

    loguru.logger.info("Metrics and parameters logged to DVC Live")

# loguru.logger.info("Model evaluation completed")
# Evaluation
# print(classification_report(y_test, y_pred, target_names=data.target_names))
