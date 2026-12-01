
import pandas as pd
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix
)

# 1. Load dataset
df = pd.read_csv("outputs/flights_cleaned.csv")

# 2. Remove rows with missing target
df = df.dropna(subset=["CANCELLED"]).copy()
df["CANCELLED"] = df["CANCELLED"].astype(int)

# 3. Extract scheduled departure hour and minute
df["DEPARTURE_HOUR"] = df["SCHEDULED_DEPARTURE"] // 100
df["DEPARTURE_MINUTE"] = df["SCHEDULED_DEPARTURE"] % 100

# 4. Select pre-flight features
numeric_features = [
    "MONTH",
    "DAY",
    "DAY_OF_WEEK",
    "DEPARTURE_HOUR",
    "DEPARTURE_MINUTE",
    "SCHEDULED_TIME",
    "DISTANCE"
]

categorical_features = [
    "AIRLINE",
    "ORIGIN_AIRPORT",
    "DESTINATION_AIRPORT"
]

features = numeric_features + categorical_features
X = df[features]
y = df["CANCELLED"]

# 5. Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

# 6. Preprocessing pipelines
numeric_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="median")),
    ("scaler", StandardScaler())
])

categorical_pipeline = Pipeline([
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("encoder", OneHotEncoder(
        handle_unknown="ignore",
        min_frequency=10
    ))
])

preprocessor = ColumnTransformer([
    ("num", numeric_pipeline, numeric_features),
    ("cat", categorical_pipeline, categorical_features)
])

# # 7. Build Logistic Regression pipeline
# model = Pipeline([
#     ("preprocessor", preprocessor),
#     ("classifier", LogisticRegression(
#         max_iter=1000,
#         class_weight="balanced",
#         random_state=42
#     ))
# ])

# # 8. Train model
# print("Training Logistic Regression...")
# model.fit(X_train, y_train)

# # 9. Make predictions
# y_pred = model.predict(X_test)
# y_prob = model.predict_proba(X_test)[:, 1]

# # 10. Evaluate model
# print("\nMODEL EVALUATION")
# print("-------------------------")

# print("Accuracy:", accuracy_score(y_test, y_pred))
# print("Precision:", precision_score(y_test, y_pred, zero_division=0))
# print("Recall:", recall_score(y_test, y_pred, zero_division=0))
# print("F1 Score:", f1_score(y_test, y_pred, zero_division=0))
# print("ROC-AUC:", roc_auc_score(y_test, y_prob))

# print("\nClassification Report:")
# print(classification_report(y_test, y_pred, zero_division=0))

# print("\nConfusion Matrix:")
# print(confusion_matrix(y_test, y_pred))

import os
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

# Create output directory
output_dir = "outputs/week4"
os.makedirs(output_dir, exist_ok=True)

# # Visualization 1: Confusion Matrix
# plt.figure(figsize=(7, 5))

# ConfusionMatrixDisplay.from_predictions(
#     y_test,
#     y_pred,
#     display_labels=["Not Cancelled", "Cancelled"],
#     cmap="Blues",
#     values_format="d"
# )

# plt.title("Logistic Regression - Confusion Matrix")
# plt.tight_layout()
# plt.savefig(
#     f"{output_dir}/logistic_confusion_matrix.png",
#     dpi=300
# )
# plt.close()

# # Visualization 2: ROC Curve
# fig, ax = plt.subplots(figsize=(7, 5))

# RocCurveDisplay.from_predictions(
#     y_test,
#     y_prob,
#     ax=ax,
#     name="Logistic Regression"
# )

# ax.set_title("Logistic Regression - ROC Curve")
# plt.tight_layout()
# plt.savefig(
#     f"{output_dir}/logistic_roc_curve.png",
#     dpi=300
# )
# plt.close()

# print("\nVisualizations saved successfully!")

from sklearn.tree import DecisionTreeClassifier

# 1. Build Decision Tree pipeline
dt_model = Pipeline([
    ("preprocessor", preprocessor),
    ("classifier", DecisionTreeClassifier(
        max_depth=12,
        min_samples_split=20,
        min_samples_leaf=10,
        class_weight="balanced",
        random_state=42
    ))
])

# 2. Train model
print("\nTraining Decision Tree...")
dt_model.fit(X_train, y_train)

# 3. Predictions
dt_pred = dt_model.predict(X_test)
dt_prob = dt_model.predict_proba(X_test)[:, 1]

# 4. Evaluation
print("\nDECISION TREE EVALUATION")
print("-------------------------")

print("Accuracy:", accuracy_score(y_test, dt_pred))
print("Precision:", precision_score(y_test, dt_pred, zero_division=0))
print("Recall:", recall_score(y_test, dt_pred, zero_division=0))
print("F1 Score:", f1_score(y_test, dt_pred, zero_division=0))
print("ROC-AUC:", roc_auc_score(y_test, dt_prob))

print("\nClassification Report:")
print(classification_report(y_test, dt_pred, zero_division=0))

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, dt_pred))

# 5. Save Decision Tree visualizations
ConfusionMatrixDisplay.from_predictions(
    y_test,
    dt_pred,
    display_labels=["Not Cancelled", "Cancelled"],
    cmap="Greens",
    values_format="d"
)

plt.title("Decision Tree - Confusion Matrix")
plt.tight_layout()
plt.savefig(
    f"{output_dir}/decision_tree_confusion_matrix.png",
    dpi=300
)
plt.close()

fig, ax = plt.subplots(figsize=(7, 5))

RocCurveDisplay.from_predictions(
    y_test,
    dt_prob,
    ax=ax,
    name="Decision Tree"
)

ax.set_title("Decision Tree - ROC Curve")
plt.tight_layout()
plt.savefig(
    f"{output_dir}/decision_tree_roc_curve.png",
    dpi=300
)
plt.close()

print("\nDecision Tree visualizations saved!")
# 6. Feature Importance Analysis

feature_names = dt_model.named_steps["preprocessor"].get_feature_names_out()

importance = dt_model.named_steps["classifier"].feature_importances_

feature_importance = pd.DataFrame({
    "Feature": feature_names,
    "Importance": importance
})

feature_importance = feature_importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nTOP 15 IMPORTANT FEATURES")
print("-------------------------")
print(feature_importance.head(15).to_string(index=False))

# # Decision Tree overfitting check

# train_pred = dt_model.predict(X_train)
# test_pred = dt_model.predict(X_test)

# print("\nOVERFITTING CHECK")
# print("-------------------------")

# print("Training Accuracy:",
#       accuracy_score(y_train, train_pred))

# print("Testing Accuracy:",
#       accuracy_score(y_test, test_pred))

# print("Training F1 Score:",
#       f1_score(y_train, train_pred))

# print("Testing F1 Score:",
#       f1_score(y_test, test_pred))

# from sklearn.ensemble import RandomForestClassifier

# # 1. Build Random Forest pipeline
# rf_model = Pipeline([
#     ("preprocessor", preprocessor),
#     ("classifier", RandomForestClassifier(
#         n_estimators=100,
#         max_depth=15,
#         min_samples_split=20,
#         min_samples_leaf=10,
#         class_weight="balanced_subsample",
#         random_state=42,
#         n_jobs=-1
#     ))
# ])

# # 2. Train model
# print("\nTraining Random Forest...")
# rf_model.fit(X_train, y_train)

# # 3. Predictions
# rf_pred = rf_model.predict(X_test)
# rf_prob = rf_model.predict_proba(X_test)[:, 1]

# # 4. Evaluation
# print("\nRANDOM FOREST EVALUATION")
# print("-------------------------")

# print("Accuracy:", accuracy_score(y_test, rf_pred))
# print("Precision:", precision_score(y_test, rf_pred, zero_division=0))
# print("Recall:", recall_score(y_test, rf_pred, zero_division=0))
# print("F1 Score:", f1_score(y_test, rf_pred, zero_division=0))
# print("ROC-AUC:", roc_auc_score(y_test, rf_prob))

# print("\nClassification Report:")
# print(classification_report(y_test, rf_pred, zero_division=0))

# print("\nConfusion Matrix:")
# print(confusion_matrix(y_test, rf_pred))

# # 5. Save confusion matrix
# ConfusionMatrixDisplay.from_predictions(
#     y_test,
#     rf_pred,
#     display_labels=["Not Cancelled", "Cancelled"],
#     cmap="Oranges",
#     values_format="d"
# )

# plt.title("Random Forest - Confusion Matrix")
# plt.tight_layout()
# plt.savefig(
#     f"{output_dir}/random_forest_confusion_matrix.png",
#     dpi=300
# )
# plt.close()

# # 6. Save ROC curve
# fig, ax = plt.subplots(figsize=(7, 5))

# RocCurveDisplay.from_predictions(
#     y_test,
#     rf_prob,
#     ax=ax,
#     name="Random Forest"
# )

# ax.set_title("Random Forest - ROC Curve")
# plt.tight_layout()
# plt.savefig(
#     f"{output_dir}/random_forest_roc_curve.png",
#     dpi=300
# )
# plt.close()

# print("\nRandom Forest visualizations saved!")

# # Model performance comparison

# results = pd.DataFrame({
#     "Model": [
#         "Logistic Regression",
#         "Decision Tree",
#         "Random Forest"
#     ],
#     "Accuracy": [
#         accuracy_score(y_test, y_pred),
#         accuracy_score(y_test, dt_pred),
#         accuracy_score(y_test, rf_pred)
#     ],
#     "Precision": [
#         precision_score(y_test, y_pred),
#         precision_score(y_test, dt_pred),
#         precision_score(y_test, rf_pred)
#     ],
#     "Recall": [
#         recall_score(y_test, y_pred),
#         recall_score(y_test, dt_pred),
#         recall_score(y_test, rf_pred)
#     ],
#     "F1 Score": [
#         f1_score(y_test, y_pred),
#         f1_score(y_test, dt_pred),
#         f1_score(y_test, rf_pred)
#     ],
#     "ROC-AUC": [
#         roc_auc_score(y_test, y_prob),
#         roc_auc_score(y_test, dt_prob),
#         roc_auc_score(y_test, rf_prob)
#     ]
# })

# print("\nFINAL MODEL COMPARISON")
# print(results.round(4).to_string(index=False))

# # Save comparison table
# results.to_csv(
#     f"{output_dir}/model_comparison.csv",
#     index=False
# )

# # Plot comparison
# plot_data = results.set_index("Model")

# ax = plot_data.plot(
#     kind="bar",
#     figsize=(12, 6),
#     width=0.8
# )

# plt.title("Machine Learning Model Performance Comparison")
# plt.ylabel("Score")
# plt.xlabel("Model")
# plt.ylim(0, 1)
# plt.xticks(rotation=0)
# plt.legend(loc="lower right")
# plt.tight_layout()

# plt.savefig(
#     f"{output_dir}/model_comparison.png",
#     dpi=300
# )

# plt.close()

# print("\nModel comparison chart saved successfully!")
