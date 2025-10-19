from kafka import KafkaConsumer
consumer = KafkaConsumer(
    'market_data',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',   # start from beginning of topic
    enable_auto_commit=True,        # auto commit offsets
    group_id='temp-consumer-group', # group name for scaling consumers
    value_deserializer=lambda x: x.decode('utf-8') , # convert bytes to string

)
for msg in consumer:
    print(f"Received: {msg.value} | Partition: {msg.partition} | Offset: {msg.offset}")