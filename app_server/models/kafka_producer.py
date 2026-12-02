"""
Kafka Producer Model
Publishes JSON messages to Kafka topics.
The producer is created lazily on first use, so the server can start even if Kafka is down.
"""

import json
import threading

from kafka import KafkaProducer

from config import settings

_producer = None
_lock = threading.Lock()


def _get_producer():
    global _producer
    with _lock:
        if _producer is None:
            _producer = KafkaProducer(
                bootstrap_servers=[settings.KAFKA_BOOTSTRAP],
                value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            )
        return _producer


def publish(topic, payload):
    """Sends a JSON payload to the given Kafka topic."""
    try:
        producer = _get_producer()
        producer.send(topic, payload)
        producer.flush()
    except Exception as e:
        print("[Kafka publish error]", e)


def close():
    """Closes the producer (called on server shutdown)."""
    global _producer
    with _lock:
        if _producer is not None:
            try:
                _producer.close()
            except Exception as e:
                print("[Kafka close error]", e)
            _producer = None
