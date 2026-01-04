import os
import sys
import json
import urllib.request
from collections import Counter
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_json, struct, count, avg, max as spark_max, min as spark_min, udf, to_timestamp, unix_timestamp, collect_list
from pyspark.sql.types import StructType, StructField, StringType, IntegerType, BinaryType, MapType
from pyspark.sql.avro.functions import from_avro, to_avro

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
TOPIC_MATCHES = os.getenv("TOPIC_MATCHES")
TOPIC_MATCHES_STATS = os.getenv("TOPIC_MATCHES_STATS")
TOPIC_WIKI = os.getenv("WIKIMEDIA_TOPIC")
TOPIC_GDELT = os.getenv("GDELT_TOPIC")

# Spark Session erstellen
spark = SparkSession.builder \
    .appName("MatchesStats") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print(f"🚀 Starting Spark Structured Streaming for matches stats...")
print(f"Reading from: {TOPIC_MATCHES}")
print(f"Writing to: {TOPIC_MATCHES_STATS}")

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
    from_json(col("value")).alias("data"),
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
    .groupBy(col(f"data.{TOPIC_GDELT}.id").alias("event_id")) \
    .agg(
        # Anzahl der Matches
        count("*").alias("matches_count"),

        # Time to edit (wikipedia article)
        avg(unix_timestamp(to_timestamp(col(f"data.{TOPIC_GDELT}.DATEADDED"), "yyyyMMddHHmmss")) - unix_timestamp(col(f"data.{TOPIC_WIKI}.timestamp"))).alias("avg_time_to_edit")
        spark_min(unix_timestamp(to_timestamp(col(f"data.{TOPIC_GDELT}.DATEADDED"), "yyyyMMddHHmmss")) - unix_timestamp(col(f"data.{TOPIC_WIKI}.timestamp"))).alias("min_time_to_edit")
        spark_max(unix_timestamp(to_timestamp(col(f"data.{TOPIC_GDELT}.DATEADDED"), "yyyyMMddHHmmss")) - unix_timestamp(col(f"data.{TOPIC_WIKI}.timestamp"))).alias("max_time_to_edit")

        count(f"data.{TOPIC_WIKI}.bot").alias("bot_count")
        count(f"data.{TOPIC_WIKI}.minor").alias("minor_count")

        avg(col(f"data.{TOPIC_WIKI}.length.new") - col(f"data.{TOPIC_WIKI}.length.old")).alias("avg_length_diff")
        spark_min(col(f"data.{TOPIC_WIKI}.length.new") - col(f"data.{TOPIC_WIKI}.length.old")).alias("min_length_diff")
        spark_max(col(f"data.{TOPIC_WIKI}.length.new") - col(f"data.{TOPIC_WIKI}.length.old")).alias("max_length_diff")
        
        avg("data.score").alias("avg_hit_score")
        spark_min("data.score").alias("min_hit_score")
        spark_max("data.score").alias("max_hit_score")

        collect_list(split(f"data.{TOPIC_WIKI}.server_name", ".")[0]).alias("lang_list")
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
            "minor_count",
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
