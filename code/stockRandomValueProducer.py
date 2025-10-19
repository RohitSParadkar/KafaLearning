# producer.py
from kafka import KafkaProducer
import json, time, random
from datetime import datetime, timezone
from kafka.errors import KafkaError

# Create a Kafka producer
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',  # make sure Kafka broker is running here
    value_serializer=lambda v: json.dumps(v).encode('utf-8'),
    retries=5,  # retry if sending fails
    linger_ms=10  # small delay to batch messages
)

symbols = ["AAPL", "GOOG", "TSLA", "MSFT"]

try:
    while True:
        data = {
            "symbol": random.choice(symbols),
            "price": round(random.uniform(100, 2000), 2),
            "volume": random.randint(1000, 10000),
            "timestamp": datetime.now(timezone.utc).isoformat()  # timezone-aware UTC
        }

        # Send data asynchronously
        future = producer.send("market_data", data)

        # Optional: block until send is successful (catch errors)
        try:
            record_metadata = future.get(timeout=10)
            print(f"Sent: {data} to {record_metadata.topic} partition {record_metadata.partition}")
        except KafkaError as e:
            print(f"Failed to send message: {e}")

        time.sleep(1)

except KeyboardInterrupt:
    print("Stopping producer...")
finally:
    producer.flush()
    producer.close()
