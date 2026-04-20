import json
from abc import ABC, abstractmethod
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OutputStrategy(ABC):
    """
    Abstract Strategy class for outputting data.
    """
    @abstractmethod
    def output(self, data: dict):
        pass
    
    @abstractmethod
    def close(self):
        """Clean up any resources such as connections."""
        pass


class ConsoleOutputStrategy(OutputStrategy):
    """
    Strategy that outputs data to the standard console.
    """
    def output(self, data: dict):
        print(f"[CONSOLE OUTPUT] {json.dumps(data)}")

    def close(self):
        # Nothing to close for console
        pass


class KafkaOutputStrategy(OutputStrategy):
    """
    Strategy that outputs data to an Apache Kafka topic.
    """
    def __init__(self, bootstrap_servers: str, topic: str):
        self.topic = topic
        try:
            from kafka import KafkaProducer
            self.producer = KafkaProducer(
                bootstrap_servers=bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8')
            )
            logger.info(f"Kafka producer initialized on {bootstrap_servers}")
        except ImportError:
            logger.error("kafka-python package is not installed. Please install it using 'pip install kafka-python'")
            self.producer = None
        except Exception as e:
            logger.error(f"Failed to connect to Kafka: {e}")
            self.producer = None

    def output(self, data: dict):
        if self.producer:
            self.producer.send(self.topic, value=data)
            logger.debug(f"Sent data to Kafka topic '{self.topic}'")
        else:
            logger.warning("Kafka producer not active. Simulating output.")
            logger.debug(f"[KAFKA SIMULATION] Sent to topic '{self.topic}': {json.dumps(data)}")

    def close(self):
        if self.producer:
            self.producer.flush()
            self.producer.close()
            logger.info("Kafka producer closed.")


class RedisOutputStrategy(OutputStrategy):
    """
    Strategy that outputs data to a Redis list (queue).
    """
    def __init__(self, host: str, port: int, db: int, queue_name: str):
        self.queue_name = queue_name
        try:
            import redis
            self.client = redis.Redis(host=host, port=port, db=db)
            # Test connection
            self.client.ping()
            logger.info(f"Redis client connected on {host}:{port}/{db}")
        except ImportError:
            logger.error("redis package is not installed. Please install it using 'pip install redis'")
            self.client = None
        except Exception as e:
            logger.error(f"Failed to connect to Redis: {e}")
            self.client = None

    def output(self, data: dict):
        if self.client:
            self.client.rpush(self.queue_name, json.dumps(data))
            logger.debug(f"Pushed data to Redis queue '{self.queue_name}'")
        else:
            logger.warning("Redis client not active. Simulating output.")
            logger.debug(f"[REDIS SIMULATION] Pushed to queue '{self.queue_name}': {json.dumps(data)}")

    def close(self):
        if self.client:
            self.client.close()
            logger.info("Redis client closed.")


class FileOutputStrategy(OutputStrategy):
    """
    Strategy that outputs data to a text file.
    """
    def __init__(self, output_file_path: str):
        self.output_file_path = output_file_path
        try:
            self.file_obj = open(self.output_file_path, 'a', encoding='utf-8')
            logger.info(f"File output strategy initialized for {output_file_path}")
        except Exception as e:
            logger.error(f"Failed to open output file {output_file_path}: {e}")
            self.file_obj = None

    def output(self, data: dict):
        if self.file_obj:
            self.file_obj.write(json.dumps(data) + '\n')
            logger.debug(f"Wrote data to file '{self.output_file_path}'")
        else:
            logger.debug(f"[FILE SIMULATION] Wrote to '{self.output_file_path}': {json.dumps(data)}")

    def close(self):
        if self.file_obj:
            self.file_obj.close()
            logger.info("File output strategy closed.")
