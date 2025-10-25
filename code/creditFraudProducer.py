# producer_csv.py
from kafka import KafkaProducer
from kafka.errors import KafkaError
import pandas as pd
import json, time
from datetime import datetime, timezone

# ======== CONFIG =========
TOPIC_NAME = "market_data"
BOOTSTRAP_SERVERS = "localhost:9092"
CSV_FILE = "../data/creditcard.csv"   # or 'data.xlsx'
DELAY = 1                     # seconds between messages
# ==========================

# Load Excel or CSV
if CSV_FILE.endswith(".xlsx"):
    df = pd.read_excel(CSV_FILE)
else:
    df = pd.read_csv(CSV_FILE)

# Drop 'Class' column if it exists
if 'Class' in df.columns:
    df = df.drop(columns=['Class'])
    print("Dropped 'Class' column before streaming")

print(f"Loaded {len(df)} records from {CSV_FILE}")

# Initialize Kafka Producer
producer = KafkaProducer(
    bootstrap_servers=BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8"),
    retries=5,
    linger_ms=10
)

try:
    for i, row in df.iterrows():
        # Convert each row to dictionary
        data = row.to_dict()

        # Add a timestamp for tracking
        data["timestamp"] = datetime.now(timezone.utc).isoformat()

        # Send to Kafka
        future = producer.send(TOPIC_NAME, value=data)

        try:
            record_metadata = future.get(timeout=10)
            print(f"Sent record {i+1}/{len(df)} → {record_metadata.topic} partition {record_metadata.partition}")
        except KafkaError as e:
            print(f"Failed to send record {i+1}: {e}")

        time.sleep(DELAY)

except KeyboardInterrupt:
    print("Stopping producer...")

finally:
    producer.flush()
    producer.close()
    print("Producer closed.")
