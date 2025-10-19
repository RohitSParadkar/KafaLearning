from kafka import KafkaProducer

# serializer automatically encodes values to bytes
producer_client = KafkaProducer(
    bootstrap_servers="localhost:9092",
    value_serializer=lambda v: str(v).encode('utf-8')
)

for i in range(100):
    producer_client.send("temperature", i)

producer_client.flush()
