from confluent_kafka import Consumer, KafkaException
import redis
import signal
import sys
import os

KAFKA_BROKER = os.getenv("KAFKA_BOOTSTRAP")
TOPIC = os.getenv("MENTIONS_STATS_TOPIC")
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
consumer.subscribe([TOPIC])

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

        if key is None:
            print("Ingnoring message with null key")
            continue

        redis_client.set(key, value)

        print(
            f"Saved in Redis | "
            f"Key={key.decode('utf-8', errors='ignore')} | "
            f"Offset={msg.offset()}"
        )

except Exception as e:
    print(f"Exception occured: {e}")

finally:
    consumer.close()
    print("Consumer closed")
