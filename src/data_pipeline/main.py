import configparser
import logging
import os
from reader import CsvDataReader
from strategies import ConsoleOutputStrategy, KafkaOutputStrategy, RedisOutputStrategy, FileOutputStrategy, OutputStrategy

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)

class DataOutputContext:
    """
    Context class that uses an OutputStrategy to output data.
    """
    def __init__(self, strategy: OutputStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: OutputStrategy):
        self._strategy = strategy

    def process_data(self, data_reader):
        for record in data_reader.read_data():
            self._strategy.output(record)
        self._strategy.close()


def load_config(config_path='config.ini'):
    config = configparser.ConfigParser()
    if not os.path.exists(config_path):
        logger.error(f"Configuration file not found: {config_path}")
        return None
    config.read(config_path)
    return config


def get_strategy(config) -> OutputStrategy:
    """
    Factory function to create a strategy based on configuration.
    """
    strategy_name = config.get('Output', 'strategy', fallback='console').lower()
    
    if strategy_name == 'kafka':
        bootstrap_servers = config.get('Kafka', 'bootstrap_servers', fallback='localhost:9092')
        topic = config.get('Kafka', 'topic', fallback='animal_data')
        logger.info(f"Using Kafka Output Strategy (Topic: {topic})")
        return KafkaOutputStrategy(bootstrap_servers, topic)
        
    elif strategy_name == 'redis':
        host = config.get('Redis', 'host', fallback='localhost')
        port = config.getint('Redis', 'port', fallback=6379)
        db = config.getint('Redis', 'db', fallback=0)
        queue_name = config.get('Redis', 'queue_name', fallback='animal_data_queue')
        logger.info(f"Using Redis Output Strategy (Queue: {queue_name})")
        return RedisOutputStrategy(host, port, db, queue_name)
    
    elif strategy_name == 'file':
        output_file = config.get('File', 'output_file', fallback='output_data.jsonl')
        logger.info(f"Using File Output Strategy (File: {output_file})")
        return FileOutputStrategy(output_file)
        
    else:
        # Default is console
        logger.info("Using Console Output Strategy")
        return ConsoleOutputStrategy()


def main():
    config = load_config('config.ini')
    if not config:
        return
        
    # Get strategy from configuration
    strategy = get_strategy(config)
    
    # Initialize the context with the strategy
    context = DataOutputContext(strategy)
    
    # Get data file path from config
    file_path = config.get('Data', 'file_path', fallback='data.csv')
    
    # Initialize Data Reader
    reader = CsvDataReader(file_path)
    
    # Process the data using the selected strategy
    logger.info("Starting data processing...")
    context.process_data(reader)
    logger.info("Data processing complete.")

if __name__ == '__main__':
    main()
