# streamProcess.py
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors.kafka import KafkaSource
from pyflink.common.serialization import SimpleStringSchema
from pyflink.java_gateway import get_gateway

def main():
    # Step 1: Add Kafka connector JAR to JVM classpath
    # ----------------------------
    gateway = get_gateway()
    gateway.jvm.java.lang.System.setProperty(
        "pipeline.jars",
        "file:///D:/Projects/Kafka/flink-jars/flink-connector-kafka-1.17.2.jar"
    )

    # Step 2: Create Flink execution environment
    # ----------------------------
    env = StreamExecutionEnvironment.get_execution_environment()
    env.set_parallelism(1)

    # Step 3: Define KafkaSource
    # ----------------------------
    source = (
        KafkaSource.builder()
        .set_bootstrap_servers("localhost:9092")  
        .set_topics("market_data")                # must match your producer
        .set_group_id("flink-group")
        .set_value_only_deserializer(SimpleStringSchema())
        .build()
    )

    # ----------------------------
    # Step 4: Add source to Flink
    ds = env.from_source(source, watermark_strategy=None, source_name="Kafka Source")
    
    # ----------------------------
    # Step 5: Print messages
    ds.print()

    # Step 6: Execute Flink job
    # ----------------------------
    env.execute("Flink Kafka Source Job")


# Run Flink job in the main thread
if __name__ == "__main__":
    main()
