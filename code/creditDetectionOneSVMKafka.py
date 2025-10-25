from kafka import KafkaConsumer
import json
import numpy as np
import pandas as pd
import joblib
from sklearn.exceptions import NotFittedError

# ================= CONFIG =================
TOPIC_NAME = "market_data"
BOOTSTRAP_SERVERS = "localhost:9092"
GROUP_ID = "fraud-detector"
MODEL_PATH = "../model/oneclass_svm_model.pkl"
SCALER_PATH = "../model/scaler.pkl"
# ==========================================

# Feature order used during training (important!)
FEATURE_COLUMNS = [
    "Time", "V1", "V2", "V3", "V4", "V5", "V6", "V7", "V8", "V9",
    "V10", "V11", "V12", "V13", "V14", "V15", "V16", "V17", "V18", "V19",
    "V20", "V21", "V22", "V23", "V24", "V25", "V26", "V27", "V28", "Amount"
]

# Load trained model and scaler
try:
    scaler = joblib.load(SCALER_PATH)
    oc_svm = joblib.load(MODEL_PATH)
    print("Model and scaler loaded successfully.\n")
except Exception as e:
    print("Error loading model or scaler:", e)
    exit()

# Create Kafka Consumer
consumer = KafkaConsumer(
    TOPIC_NAME,
    bootstrap_servers=BOOTSTRAP_SERVERS,
    auto_offset_reset="earliest",
    enable_auto_commit=True,
    group_id=GROUP_ID,
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
)

print("Listening for incoming transactions...\n")

try:
    for msg in consumer:
        data = msg.value  # incoming dict from Kafka

        # Clean data: remove non-feature columns
        data_clean = {k: v for k, v in data.items() if k not in ["timestamp", "Class"]}

        # Ensure all features exist; fill missing with 0
        for col in FEATURE_COLUMNS:
            if col not in data_clean:
                data_clean[col] = 0.0

        # Convert to DataFrame with same column order
        X_new = pd.DataFrame([data_clean], columns=FEATURE_COLUMNS)

        try:
            # Scale input
            X_scaled = scaler.transform(X_new)

            # Predict with One-Class SVM
            pred = oc_svm.predict(X_scaled)

            if pred[0] == -1:
                print("FRAUD DETECTED!\n", data, "\n")
            else:
                print("Normal transaction.\n")

        except ValueError as e:
            print(f"Skipping record (feature mismatch): {e}\n")
        except NotFittedError:
            print("Model not fitted. Please train before streaming.")
            break

except KeyboardInterrupt:
    print("\n Stopping consumer...")
finally:
    consumer.close()
    print("Consumer closed.")
