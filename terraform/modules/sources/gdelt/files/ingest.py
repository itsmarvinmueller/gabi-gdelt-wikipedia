import os
import time
import json
import requests
import zipfile
import tempfile
import shutil
import pandas as pd
from confluent_kafka import Producer
from confluent_kafka.schema_registry import SchemaRegistryClient
from confluent_kafka.schema_registry.avro import AvroSerializer
from confluent_kafka.serialization import SerializationContext, MessageField

# CONFIG
KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
REGISTRY_URL = os.getenv("SCHEMA_REGISTRY_URL")

FEED_TYPE = os.getenv("GDELT_FEED_TYPE")

TOPIC_NAME = os.getenv("TOPIC_NAME")
SCHEMA_ID = os.getenv("SCHEMA_ARTIFACT_ID")

GDELT_BASE_URL = "http://data.gdeltproject.org/gdeltv2/lastupdate.txt"
STATE_FILE = "/data/gdelt_last_url.txt"
POLL_INTERVAL = 300

FILE_SUFFIX = ".export.CSV.zip" if FEED_TYPE == "export" else ".mentions.CSV.zip"

print(f"🤖 GDELT Ingester started.")
print(f"🔧 Mode: {FEED_TYPE} (Suffix: {FILE_SUFFIX})")
print(f"🎯 Target: Topic '{TOPIC_NAME}' with Schema '{SCHEMA_ID}'")
print(f"🔧 Setup: Broker={KAFKA_BROKER}, Registry={REGISTRY_URL}")

schema_registry_client = SchemaRegistryClient({'url': REGISTRY_URL + "/apis/ccompat/v6"})
producer = Producer({'bootstrap.servers': KAFKA_BROKER})

def load_schema_info():
    """Loads schema and builds a type map for Pandas/casting"""
    print(f"⏳ Loading schema '{SCHEMA_ID}'...")
    try:
        schema_version = schema_registry_client.get_latest_version(SCHEMA_ID)
        schema_str = schema_version.schema.schema_str
        schema_dict = json.loads(schema_str)
        
        col_names = []
        col_types = {}

        for field in schema_dict['fields']:
            name = field['name']
            raw_type = field['type']
            
            simple_type = "string"
            if isinstance(raw_type, list):
                types = [t for t in raw_type if t != "null"]
                if types: simple_type = types[0]
            elif isinstance(raw_type, str):
                simple_type = raw_type
            
            col_names.append(name)
            col_types[name] = simple_type
            
        print(f"✅ Schema loaded. {len(col_names)} columns.")
        return schema_str, col_names, col_types

    except Exception as e:
        print(f"❌ Error loading schema: {e}")
        exit(1)

SCHEMA_STR, CSV_COLUMNS, COLUMN_TYPES = load_schema_info()
avro_serializer = AvroSerializer(schema_registry_client, SCHEMA_STR)

def delivery_report(err, msg):
    if err is not None:
        print(f"❌ Delivery failed: {err}")

def cast_row(record):
    """Converts strings from the CSV into the types of the Avro schema"""
    for col, value in record.items():
        if value is None: continue
        
        target_type = COLUMN_TYPES.get(col, "string")
        
        try:
            if target_type in ["int", "long"]:
                record[col] = int(float(value))
            elif target_type in ["double", "float"]:
                record[col] = float(value)
        except ValueError:
            record[col] = None 
    return record

def get_latest_url():
    try:
        r = requests.get(GDELT_BASE_URL, timeout=10); r.raise_for_status()
        for line in r.text.splitlines():
            parts = line.split(" ")
            if len(parts) >= 3:
                url = parts[2]
                if url.endswith(FILE_SUFFIX):
                    return url
    except Exception as e:
        print(f"⚠️ Update-Check Error: {e}")
    return None

def process_url(url):
    tmp = tempfile.mkdtemp()
    try:
        print(f"⬇️ Downloading: {url}")
        zip_path = os.path.join(tmp, "data.zip")
        with requests.get(url, stream=True) as r:
            with open(zip_path, 'wb') as f: shutil.copyfileobj(r.raw, f)
        
        target_csv = None
        with zipfile.ZipFile(zip_path, 'r') as z:
            for name in z.namelist():
                if FEED_TYPE in name.lower() in name.lower():
                    z.extract(name, tmp)
                    target_csv = os.path.join(tmp, name)
                    break
        
        if not target_csv:
            print("❌ Keine passende CSV im ZIP gefunden.")
            return False

        print("📖 Reading CSV & Processing...")
        
        df = pd.read_csv(
            target_csv, 
            sep='\t', 
            header=None, 
            names=CSV_COLUMNS, 
            dtype=object,
            on_bad_lines='skip'
        )

        df = df.where(pd.notnull(df), None)

        print(f"🚀 Sending {len(df)} Events...")

        for i, row in df.iterrows():
            record = row.to_dict()
            record = cast_row(record)

            kafka_key = None
            if record.get('GlobalEventID') is not None:
                kafka_key = str(record['GlobalEventID'])

            producer.produce(
                topic=TOPIC_NAME,
                key=kafka_key,
                value=avro_serializer(record, SerializationContext(TOPIC_NAME, MessageField.VALUE)),
                on_delivery=delivery_report
            )
            if i % 2000 == 0: producer.poll(0)

        producer.flush()
        print("✅ Finished.")
        return True

    except Exception as e:
        print(f"❌ Processing Error: {e}")
        return False
    finally:
        shutil.rmtree(tmp)

def main():
    last_url = ""
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE) as f: last_url = f.read().strip()

    while True:
        url = get_latest_url()
        if url and url != last_url:
            if process_url(url):
                last_url = url
                with open(STATE_FILE, 'w') as f: f.write(url)
        else:
            print("💤 Waiting...")
        
        print(f"⏳ Sleeping for {POLL_INTERVAL} seconds...")
        time.sleep(POLL_INTERVAL)

if __name__ == "__main__":
    main()
