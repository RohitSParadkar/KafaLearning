import json
from kafka import KafkaConsumer
from pymongo import MongoClient

# --- Kafka Consumer ---
consumer = KafkaConsumer(
    'market_data',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',
    enable_auto_commit=True,
    group_id='mongo-consumer-group',
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

# --- MongoDB Connection ---
client = MongoClient('mongodb://localhost:27017/')
db = client["marketdb"]
collection = db["stocks"]

print("Kafka Consumer connected")
print("MongoDB Community Server connected")

# --- Consume & Insert ---
for msg in consumer:
    data = msg.value
    record = {
        **data,
        "partition": msg.partition,
        "offset": msg.offset
    }
    collection.insert_one(record)
    print(f"💾 Stored in MongoDB: {record}")
