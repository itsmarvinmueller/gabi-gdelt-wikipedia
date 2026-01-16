import os
import sys
import json
import urllib.request
from collections import Counter
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_json, struct, count, avg, max as spark_max, min as spark_min, udf, to_timestamp, unix_timestamp, collect_list, split, sum as spark_sum
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, BinaryType, MapType
from pyspark.sql.avro.functions import from_avro, to_avro

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
REGISTRY_URL = os.getenv("SCHEMA_REGISTRY_COMPAT")
TOPIC_MATCHES = os.getenv("MATCHES_TOPIC")
TOPIC_MATCHES_STATS = os.getenv("MATCHES_STATS_TOPIC")
WIKI_NAME = os.getenv("WIKIMEDIA_TOPIC")
GDELT_NAME = os.getenv("GDELT_TOPIC")

GDELT_NAME = "gdelt"
WIKI_NAME = "wiki"

# Spark Session erstellen
spark = SparkSession.builder \
    .appName("Matches-Stats") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print(f"🚀 Starting Spark Structured Streaming for matches stats...")
print(f"Reading from: {TOPIC_MATCHES}")
print(f"Writing to: {TOPIC_MATCHES_STATS}")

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
print(f"⏳ Loading schema for '{TOPIC_MATCHES}'...")
schema = get_schema_json(TOPIC_MATCHES + "-value")
print(f"✅ Schema loaded.")

# Kafka Stream lesen
kafka_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("subscribe", TOPIC_MATCHES) \
    .option("startingOffsets", "earliest") \
    .load()

# Daten deserialisieren
matches_df = kafka_stream.select(
    col("key").cast("string").alias("kafka_key"),
    from_avro(strip_confluent_header(col("value")), schema).alias("data"),
    col("timestamp")
)

@udf(MapType(StringType(), IntegerType()))
def count_strings(strings_list):
    if strings_list is None:
        return {}
    return dict(Counter(strings_list))

# Stateful Aggregation definieren
# Berechne Statistiken pro GlobalEventID
stats_df = matches_df \
    .groupBy(col(f"data.{GDELT_NAME}.id").alias("event_id")) \
    .agg(
        # Anzahl der Matches
        count("*").alias("matches_count"),

        # Time to edit (wikipedia article)
        avg(col(f"data.{WIKI_NAME}.timestamp") - unix_timestamp(to_timestamp(col(f"data.{GDELT_NAME}.DATEADDED").cast("string"), "yyyyMMddHHmmss"))).alias("avg_time_to_edit"),
        spark_min(col(f"data.{WIKI_NAME}.timestamp") - unix_timestamp(to_timestamp(col(f"data.{GDELT_NAME}.DATEADDED").cast("string"), "yyyyMMddHHmmss"))).alias("min_time_to_edit"),
        spark_max(col(f"data.{WIKI_NAME}.timestamp") - unix_timestamp(to_timestamp(col(f"data.{GDELT_NAME}.DATEADDED").cast("string"), "yyyyMMddHHmmss"))).alias("max_time_to_edit"),

        spark_sum(col(f"data.{WIKI_NAME}.bot").cast("int")).alias("bot_count"),
        avg(col(f"data.{WIKI_NAME}.bot").cast("int")).alias("avg_bot"),
        spark_sum(col(f"data.{WIKI_NAME}.minor").cast("int")).alias("minor_count"),
        avg(col(f"data.{WIKI_NAME}.minor").cast("int")).alias("avg_minor"),

        avg(col(f"data.{WIKI_NAME}.length.new") - col(f"data.{WIKI_NAME}.length.old")).alias("avg_length_diff"),
        spark_min(col(f"data.{WIKI_NAME}.length.new") - col(f"data.{WIKI_NAME}.length.old")).alias("min_length_diff"),
        spark_max(col(f"data.{WIKI_NAME}.length.new") - col(f"data.{WIKI_NAME}.length.old")).alias("max_length_diff"),
        
        avg("data.score").alias("avg_hit_score"),
        spark_min("data.score").alias("min_hit_score"),
        spark_max("data.score").alias("max_hit_score"),

        collect_list(split(f"data.{WIKI_NAME}.server_name", "\\.")[0]).alias("lang_list")
    ) \
    .withColumn("lang_dict", count_strings(col("lang_list"))) \
    .select(
        col("event_id").cast("string").alias("key"),
        to_json(struct(
            "event_id",
            "matches_count",
            "avg_time_to_edit",
            "min_time_to_edit",
            "max_time_to_edit",
            "bot_count",
            "avg_bot",
            "minor_count",
            "avg_minor",
            "avg_length_diff",
            "min_length_diff",
            "max_length_diff",
            "avg_hit_score",
            "min_hit_score",
            "max_hit_score",
            "lang_dict"
        )).alias("value")
    )

# Zurück zu Kafka schreiben
query = stats_df.writeStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BROKER) \
    .option("topic", TOPIC_MATCHES_STATS) \
    .option("checkpointLocation", "/tmp/spark-checkpoints/matches-stats") \
    .outputMode("update") \
    .start()

print("✅ Streaming query started")
query.awaitTermination()
