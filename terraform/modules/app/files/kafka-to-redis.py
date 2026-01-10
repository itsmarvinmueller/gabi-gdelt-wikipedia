from confluent_kafka import Consumer, KafkaException
import redis
import signal
import sys
import os
import json

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
MENTIONS_STATS_TOPIC = os.getenv("MENTIONS_STATS_TOPIC")
MATCHES_STATS_TOPIC = os.getenv("MATCHES_STATS_TOPIC")
EXPORTS_STATS_TOPIC = os.getenv("EXPORTS_STATS_TOPIC")
REDIS_HOST = os.getenv("REDIS_HOST")
REDIS_PORT = os.getenv("REDIS_PORT")
REDIS_DB = os.getenv("REDIS_DB")

KAFKA_CONFIG = {
    "bootstrap.servers": KAFKA_BROKER,
    "group.id": "redis",
    "auto.offset.reset": "earliest",
    "enable.auto.commit": True,
    'fetch.min.bytes': 1048576,
    'fetch.wait.max.ms': 50,
    'queued.min.messages': 100000,
    'session.timeout.ms': 45000,
}

REDIS_CONFIG = {
    "host": REDIS_HOST,
    "port": REDIS_PORT,
    "db": REDIS_DB,
    "decode_responses": False
}

consumer = Consumer(KAFKA_CONFIG)
consumer.subscribe([MENTIONS_STATS_TOPIC, MATCHES_STATS_TOPIC, EXPORTS_STATS_TOPIC])

redis_client = redis.Redis(**REDIS_CONFIG)

running = True


def shutdown(sig, frame):
    global running
    print("Shutting down...")
    running = False


signal.signal(signal.SIGINT, shutdown)
signal.signal(signal.SIGTERM, shutdown)


try:
    while running:
        msg = consumer.poll(timeout=1.0)

        if msg is None:
            continue

        if msg.error():
            raise KafkaException(msg.error())

        key = msg.key()
        value = msg.value()
        topic = msg.topic()

        if key is None:
            print("Ingnoring message with null key")
            continue

        try:
            # Parse the incoming JSON value
            incoming_data = json.loads(value.decode('utf-8'))
        except (json.JSONDecodeError, UnicodeDecodeError) as e:
            print(f"Error parsing JSON for key {key}: {e}")
            continue

        # Get existing data from Redis if it exists
        existing_value = redis_client.get(key)
        if existing_value:
            try:
                existing_data = json.loads(existing_value.decode('utf-8'))
            except (json.JSONDecodeError, UnicodeDecodeError):
                existing_data = {}
        else:
            existing_data = {}

        # Merge data: combine all fields without overwriting
        merged_data = {**existing_data, **incoming_data}

        # Store the merged data back to Redis as JSON
        merged_value = json.dumps(merged_data, ensure_ascii=False)
        redis_client.set(key, merged_value)

        print(
            f"Saved in Redis | "
            f"Topic={topic} | "
            f"Key={key.decode('utf-8', errors='ignore')} | "
            f"Offset={msg.offset()}"
        )

except Exception as e:
    print(f"Exception occured: {e}")

finally:
    consumer.close()
    print("Consumer closed")
