import os
import json
from pyspark.sql import SparkSession
from pyspark.sql.functions import col

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_DB = os.getenv("REDIS_DB")

TOPICS = [
    os.getenv("MENTIONS_STATS_TOPIC"),
    os.getenv("MATCHES_STATS_TOPIC"),
    os.getenv("EXPORTS_STATS_TOPIC")
]
TOPICS_STR = ",".join([t for t in TOPICS if t])

spark = SparkSession.builder \
    .appName("Kafka-to-Redis") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print(f"Starting Spark Structured Streaming for embedder...")
print(f"Reading from: {TOPICS}")

def process_partition(iterator):
    """
    Läuft auf den Workern. 
    Verbindet sich mit Redis und führt den Merge durch.
    """
    import redis
    
    # 1. Verbindung aufbauen (1x pro Partition/Worker Thread)
    # decode_responses=True spart uns das manuelle .decode('utf-8')
    r = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=REDIS_DB, decode_responses=True)
    
    # Pipeline für bessere Performance (optional, hier machen wir es iterativ für Logik-Sicherheit)
    for row in iterator:
        key = row.key
        new_val_str = row.value
        
        if not key or not new_val_str:
            continue
            
        try:
            # A. Eingehende Daten parsen
            incoming_data = json.loads(new_val_str)
            
            # B. Existierende Daten lesen (Read)
            existing_val_str = r.get(key)
            
            if existing_val_str:
                try:
                    existing_data = json.loads(existing_val_str)
                except:
                    existing_data = {}
            else:
                existing_data = {}
            
            # C. Mergen (Modify) - Python Dictionary Merge
            # incoming überschreibt existing bei Konflikten
            merged_data = {**existing_data, **incoming_data}
            
            # D. Schreiben (Write)
            r.set(key, json.dumps(merged_data, ensure_ascii=False))
            
        except Exception as e:
            print(f"Error processing key {key}: {e}")

df = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("subscribe", TOPICS_STR) \
    .option("startingOffsets", "earliest") \
    .option("kafka.group.id", "kafka-to-redis") \
    .load()

df_processed = df.select(
    col("key").cast("string"),
    col("value").cast("string")
)

def write_to_redis(batch_df, epoch_id):
    # Performance-Tipp: Repartitionierung nach Key!
    # Das stellt sicher, dass alle Updates für "Key A" im gleichen Worker landen.
    # Das reduziert Race Conditions beim Read-Modify-Write massiv.
    batch_df.repartition(col("key")).foreachPartition(process_partition)

query = df_processed.writeStream \
    .foreachBatch(write_to_redis) \
    .option("checkpointLocation", "/tmp/spark-checkpoints/kafka-to-redis") \
    .trigger(processingTime="1 seconds") \
    .start()

query.awaitTermination()