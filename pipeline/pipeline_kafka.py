import json
from time import time
from typing import Generator
from confluent_kafka import KafkaException, Consumer

from psycopg2.extensions import connection
from connection import get_rds_connection, get_secret
from insert import add_kiosk_to_database
from pipeline.pipeline import execute_sql_file


def get_data_from_consumer(consumer: Consumer, topics: list[str]) -> Generator[dict, None, None]:
    '''yields data obtained from a kafka consumer continually '''
    try:
        consumer.subscribe(topics)
        while True:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                continue

            if msg.error():
                raise KafkaException(msg.error())
            else:
                yield json.loads(msg.value().decode("utf-8"))
    finally:
        consumer.close()


def kafka_pipeline(conn: connection) -> None:
    '''runs the kafka pipeline, which extracts the data from the kafka topic and loads it into the database'''
    secrets = get_secret()
    my_consumer = get_consumer(secrets)

    for msg in get_data_from_consumer(my_consumer, [secrets["TOPIC"]]):
        add_kiosk_to_database(conn, msg)


def get_consumer(secrets: dict[str, str]):
    '''returns a kafka consumer using the secrets in secrets'''
    consumer_conf = {
        "bootstrap.servers": secrets["BOOTSTRAP_SERVERS"],
        "security.protocol": secrets["SECURITY_PROTOCOL"],
        "sasl.mechanisms": secrets["SASL_MECHANISM"],
        "sasl.username": secrets["USERNAME"],
        "sasl.password": secrets["PASSWORD"],
        "group.id": secrets["GROUP"],
        "auto.offset.reset": secrets["AUTO_OFFSET"],
    }
    return Consumer(consumer_conf)


def apply_schema_to_db(conn: connection, max_attempts: int, delay_seconds: int) -> None:
    '''applies the schema in schema.sql to the database connected to by conn
    If the connection fails, it will retry up to max_attempts times, waiting delay_seconds between attempts.'''
    for attempt in range(1, max_attempts + 1):
        try:
            execute_sql_file(conn, './pipeline/schema.sql')
        except Exception as e:
            if attempt < max_attempts:
                time.sleep(delay_seconds)
            else:
                raise TimeoutError(
                    f"Failed to apply schema after {max_attempts} attempts: {e}")


if __name__ == "__main__":
    with get_rds_connection() as conn:
        apply_schema_to_db(conn, max_attempts=100, delay_seconds=5)
        kafka_pipeline(conn)
