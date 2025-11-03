from kafka import KafkaConsumer
consumer = KafkaConsumer(
    'market_data',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='earliest',   
    enable_auto_commit=True,       
    group_id='temp-consumer-group', 
    value_deserializer=lambda x: x.decode('utf-8') ,

)
for msg in consumer:
    print(f"Received: {msg.value} | Partition: {msg.partition} | Offset: {msg.offset}")