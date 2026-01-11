import os
import sys
import json
import urllib.request
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_json, struct, count, avg, max as spark_max, min as spark_min, udf, to_timestamp, unix_timestamp
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, BinaryType
from pyspark.sql.avro.functions import from_avro, to_avro

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
REGISTRY_URL = os.getenv("SCHEMA_REGISTRY_COMPAT")
TOPIC_GDELT_MENTIONS = os.getenv("GDELT_MENTIONS_TOPIC")
TOPIC_MENTIONS_STATS = os.getenv("MENTIONS_STATS_TOPIC")

# Spark Session erstellen
spark = SparkSession.builder \
    .appName("Mentions-Stats") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print(f"🚀 Starting Spark Structured Streaming for mentions stats...")
print(f"Reading from: {TOPIC_GDELT_MENTIONS}")
print(f"Writing to: {TOPIC_MENTIONS_STATS}")

# Kafka Stream lesen
kafka_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("subscribe", TOPIC_GDELT_MENTIONS) \
    .option("startingOffsets", "earliest") \
    .load()

# Confluent wire format: 1 magic byte + 4-byte schema id prefix
def _strip_confluent_header(b: bytes):
    try:
        if b is None:
            return None
        # Drop first 5 bytes (magic + schema id)
        return b[5:] if len(b) > 5 else b
    except Exception:
        return b

strip_confluent_header = udf(_strip_confluent_header, BinaryType())

def get_schema_json(artifact_id):
    url = f"{REGISTRY_URL}/apis/registry/v2/groups/default/artifacts/{artifact_id}"
    print(f"⏳ Load schema '{artifact_id}' from {url}...")
    try:
        with urllib.request.urlopen(url) as response:
            if response.status != 200:
                raise Exception(f"HTTP {response.status}")
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"❌ Error at loading {artifact_id}: {e}")
        sys.exit(1)

# Schema für das Topic holen
print(f"⏳ Loading schema for '{TOPIC_GDELT_MENTIONS}'...")
schema = get_schema_json(TOPIC_GDELT_MENTIONS + "-value")

print(f"✅ Schema loaded.")

# Daten deserialisieren
mentions_df = kafka_stream.select(
    col("key").cast("string").alias("kafka_key"),
    from_avro(strip_confluent_header(col("value")), schema).alias("data"),
    col("timestamp")
)

# Stateful Aggregation definieren
# Berechne Statistiken pro GlobalEventID
stats_df = mentions_df \
    .groupBy(col("data.GlobalEventID").alias("event_id")) \
    .agg(
        # Anzahl der Mentions
        count("*").alias("mention_count"),
        
        # Differenz zwischen MentionTimeDate und EventTimeDate
        avg(unix_timestamp(to_timestamp(col("data.MentionTimeDate").cast("string"), "yyyyMMddHHmmss")) - unix_timestamp(to_timestamp(col("data.EventTimeDate").cast("string"), "yyyyMMddHHmmss"))).alias("avg_time_diff"),
        spark_max(unix_timestamp(to_timestamp(col("data.MentionTimeDate").cast("string"), "yyyyMMddHHmmss")) - unix_timestamp(to_timestamp(col("data.EventTimeDate").cast("string"), "yyyyMMddHHmmss"))).alias("max_time_diff"),
        
        # SentenceID Statistiken
        avg("data.SentenceID").alias("avg_sentence_id"),
        spark_min("data.SentenceID").alias("min_sentence_id"),
        spark_max("data.SentenceID").alias("max_sentence_id"),
        
        # InRawText Statistiken
        avg("data.InRawText").alias("avg_in_raw_text"),
        spark_min("data.InRawText").alias("min_in_raw_text"),
        spark_max("data.InRawText").alias("max_in_raw_text"),
        
        # Confidence Statistiken
        avg("data.Confidence").alias("avg_confidence"),
        spark_min("data.Confidence").alias("min_confidence"),
        spark_max("data.Confidence").alias("max_confidence"),
        
        # MentionDocLen Statistiken
        avg("data.MentionDocLen").alias("avg_doc_len"),
        spark_min("data.MentionDocLen").alias("min_doc_len"),
        spark_max("data.MentionDocLen").alias("max_doc_len"),
        
        # MentionDocTone Statistiken
        avg("data.MentionDocTone").alias("avg_doc_tone"),
        spark_min("data.MentionDocTone").alias("min_doc_tone"),
        spark_max("data.MentionDocTone").alias("max_doc_tone")
    ) \
    .select(
        col("event_id").cast("string").alias("key"),
        to_json(struct(
            "event_id",
            "mention_count",
            "avg_time_diff",
            "max_time_diff",
            "avg_sentence_id",
            "min_sentence_id",
            "max_sentence_id",
            "avg_in_raw_text",
            "min_in_raw_text",
            "max_in_raw_text",
            "avg_confidence",
            "min_confidence",
            "max_confidence",
            "avg_doc_len",
            "min_doc_len",
            "max_doc_len",
            "avg_doc_tone",
            "min_doc_tone",
            "max_doc_tone"
        )).alias("value")
    )

# Zurück zu Kafka schreiben
query = stats_df.writeStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("topic", TOPIC_MENTIONS_STATS) \
    .option("checkpointLocation", "/tmp/spark-checkpoints/mentions-stats") \
    .outputMode("update") \
    .start()

print("✅ Streaming query started")
query.awaitTermination()
