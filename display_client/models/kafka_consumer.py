"""
Kafka Consumer Model
Subscribes to topics and yields messages as Python dictionaries.
"""

import json

from kafka import KafkaConsumer


class KafkaService:
    def __init__(self, topics, bootstrap_servers="localhost:9092", group_id="display_client"):
        self.consumer = KafkaConsumer(
            *topics,
            bootstrap_servers=bootstrap_servers,
            auto_offset_reset="latest",
            group_id=group_id,
        )

    def listen(self):
        """Generator that yields JSON-decoded messages from Kafka."""
        for msg in self.consumer:
            yield json.loads(msg.value)
