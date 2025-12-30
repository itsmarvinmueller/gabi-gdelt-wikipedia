import json
import sys
import urllib.request
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json, to_json, expr, struct, current_timestamp, lit, concat, unbase64
from pyspark.sql.avro.functions import from_avro, to_avro
from pyspark.sql.types import StructType, StructField, StringType, BooleanType, LongType, IntegerType

KAFKA_BOOTSTRAP = "${bootstrap_server}"
REGISTRY_URL    = "${schema_registry_url}/apis/registry/v2"

TOPIC_IN        = "${wikimedia_topic_raw}"
TOPIC_OUT       = "${wikimedia_topic_clean}"

ID_ENVELOPE     = "${wikimedia_topic_raw}-value"
ID_CONTENT      = "${wikimedia_schema_artifact_id}" 

def get_schema_global_id(artifact_id):
    url = f"{REGISTRY_URL}/groups/default/artifacts/{artifact_id}/meta"
    try:
        with urllib.request.urlopen(url) as response:
             meta = json.loads(response.read().decode('utf-8'))
             return int(meta.get("globalId", meta.get("contentId", 0)))
    except Exception as e:
        print(f"❌ Error at getting global id for {artifact_id}: {e}")
        sys.exit(1)

schema_global_id = get_schema_global_id(ID_CONTENT)
header_bytes = bytearray([0]) + int(schema_global_id).to_bytes(4, byteorder='big')

def get_schema_json(artifact_id):
    url = f"{REGISTRY_URL}/groups/default/artifacts/{artifact_id}"
    print(f"⏳ Load schema '{artifact_id}' from {url}...")
    try:
        with urllib.request.urlopen(url) as response:
            if response.status != 200:
                raise Exception(f"HTTP {response.status}")
            return response.read().decode('utf-8')
    except Exception as e:
        print(f"❌ Error at loading {artifact_id}: {e}")
        sys.exit(1)

def avro_to_spark_type(avro_field):
    f_type = avro_field['type']
    if isinstance(f_type, list):
        non_null = [t for t in f_type if t != "null"]
        if not non_null: return StringType()
        f_type = non_null[0]
    
    if isinstance(f_type, dict) and f_type.get('type') == 'record':
        return build_spark_schema(f_type)
        
    if f_type == 'string':  return StringType()
    if f_type == 'boolean': return BooleanType()
    if f_type == 'long':    return LongType()
    if f_type == 'int':     return IntegerType()
    return StringType()

def build_spark_schema(avro_dict):
    fields = []
    for field in avro_dict['fields']:
        s_type = avro_to_spark_type(field)
        fields.append(StructField(field['name'], s_type, True))
    return StructType(fields)

spark = SparkSession.builder \
    .appName("Wikimedia-ETL") \
    .getOrCreate()
spark.sparkContext.setLogLevel("WARN")

print("--- Load Schemas ---")
envelope_schema_str = get_schema_json(ID_ENVELOPE)
content_schema_str  = get_schema_json(ID_CONTENT)
content_schema_spark = build_spark_schema(json.loads(content_schema_str))

raw_stream = spark.readStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP) \
    .option("subscribe", TOPIC_IN) \
    .option("startingOffsets", "earliest") \
    .load()

decoded_envelope = raw_stream.select(
    from_avro(col("value"), envelope_schema_str).alias("envelope")
)

parsed_df = decoded_envelope.select(
    from_json(col("envelope.data"), content_schema_spark).alias("wiki_data")
)

#clean_df = parsed_df.select(
#    col("wiki_data.*"),
#    (col("wiki_data.length.new") - col("wiki_data.length.old")).alias("diff_bytes"),
#    current_timestamp().alias("processed_at")
#)

kafka_output = parsed_df.select(
    col("wiki_data.meta.id").alias("key"),
    concat(
        lit(header_bytes),
        to_avro(col("wiki_data"), content_schema_str) 
    ).alias("value")
)

query = kafka_output.writeStream \
    .format("kafka") \
    .option("kafka.bootstrap.servers", KAFKA_BOOTSTRAP) \
    .option("topic", TOPIC_OUT) \
    .option("checkpointLocation", "/tmp/checkpoints/etl") \
    .outputMode("append") \
    .start()

query.awaitTermination()