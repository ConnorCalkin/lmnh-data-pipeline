import json
from datetime import datetime
import re
import os
import csv
import logging
from functools import cache

from psycopg2 import sql
from psycopg2.extensions import connection
from connection import get_rds_connection, get_museum_connection, execute_get
from conversion import convert_kiosk_row

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def get_or_create_id(cur: connection.cursor, table_name: str, column_name: str, value: str) -> int:
    """Securely fetches or creates a reference ID using psycopg2.sql"""

    select_query = sql.SQL("SELECT {} FROM {} WHERE {} = %s").format(
        sql.Identifier(f"{table_name}_id"),
        sql.Identifier(table_name),
        sql.Identifier(column_name)
    )

    cur.execute(select_query, (value,))
    row = cur.fetchone()

    if row:
        return row[0]

    insert_query = sql.SQL("INSERT INTO {} ({}) VALUES (%s) RETURNING {}").format(
        sql.Identifier(table_name),
        sql.Identifier(column_name),
        sql.Identifier(f"{table_name}_id")
    )
    cur.execute(insert_query, (value,))
    return cur.fetchone()[0]


def process_exhibition(conn: connection, data: dict) -> None:
    ''''processes the exhibition data in data and inserts it into the database using the connection conn'''
    try:
        with conn.cursor() as cur:
            raw_id = data["EXHIBITION_ID"]
            numeric_id = int(re.search(r'\d+', raw_id).group())

            floor_id = get_or_create_id(
                cur, "floor", "floor_name", data["FLOOR"])
            dept_id = get_or_create_id(
                cur, "department", "department_name", data["DEPARTMENT"])

            clean_date = datetime.strptime(
                data["START_DATE"], "%d/%m/%y").date()

            insert_stmt = sql.SQL("""
                INSERT INTO exhibition (exhibition_id, exhibition_name, department_id, floor_id, start_date, description)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON CONFLICT (exhibition_id) DO NOTHING;
            """)

            cur.execute(insert_stmt, (
                numeric_id,
                data["EXHIBITION_NAME"],
                dept_id,
                floor_id,
                clean_date,
                data["DESCRIPTION"]
            ))
        conn.commit()
    except Exception as e:
        conn.rollback()
        logger.error(f"Error inserting exhibition data: {e}")


def import_csv_data(conn: connection, file_path: str) -> None:
    '''imports the kiosk csv data into the database using the connection conn and the csv file at file_path'''
    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            add_kiosk_to_database(conn, row)
    logger.info("Finished importing kiosk data into the database.")


@cache
def get_exhibition_ids(conn):
    '''
    gets all of the exhibition ids from the exhibition table
    the value is cached to prevent unnecessary network calls
    '''
    ids = execute_get(
        conn,
        "SELECT exhibition_id FROM exhibition;"
    )
    return set(id[0] for id in ids)


@cache
def get_event_ids(conn):
    '''
    gets all of the event ids from the event table
    the value is cached to prevent unnecessary network calls
    '''
    ids = execute_get(
        conn,
        "SELECT event_id FROM event;"
    )
    return set(id[0] for id in ids)


@cache
def get_rating_ids(conn):
    '''
    gets all of the rating ids from the rating table
    the value is cached to prevent unnecessary network calls
    '''
    ids = execute_get(
        conn,
        "SELECT rating_id FROM rating;"
    )
    return set(id[0] for id in ids)


def add_kiosk_to_database(conn: connection, row: dict) -> None:
    '''adds a kiosk row to the database using the connection conn and the data in row'''

    try:
        with conn.cursor() as cur:
            # converting all of the values in the row to the correct format and checking that they are valid
            row = convert_kiosk_row(
                row,
                exhibition_ids=get_exhibition_ids(conn),
                event_ids=get_event_ids(conn),
                rating_ids=get_rating_ids(conn)
            )

            insert_stmt = sql.SQL("""
                INSERT INTO kiosk_output (at, exhibition_id, rating_id, event_id)
                VALUES (%s, %s, %s, %s)
            """)

            cur.execute(insert_stmt, (
                row['at'],
                row['site'],
                row['rating_id'],
                row['event_id']
            ))

            conn.commit()
    except Exception as e:
        # This will happen if there is an error in the data inputted that was not captured in the validation steps
        conn.rollback()
        logger.error(f"Error inserting kiosk {row} data: {e}")


def insert_exhibits(conn: connection, file_path: str) -> None:
    '''inserts the exhibit data into the database using the connection conn and the exhibit files in file_path'''
    exhibits_path = file_path
    exhibits_dirs = os.listdir(exhibits_path)

    for directory in exhibits_dirs:
        with open(exhibits_path+directory, 'r', encoding='utf-8') as f:
            data = json.load(f)
        process_exhibition(conn, data)
    logger.info("Finished inserting exhibits into the database.")


def insert_kiosks(conn: connection, file_path: str) -> None:
    '''inserts the kiosk data into the database using the connection conn and the kiosk files in file_path'''
    import_csv_data(conn, file_path)


def insert_data_into_rds():
    '''inserts the data into the rds database'''
    with get_rds_connection() as conn:
        insert_exhibits(conn, './data/exhibits/')
        insert_kiosks(conn, './data/kiosk/combined_output.csv')


def insert_data_into_local_db():
    '''inserts the data into the local museum database'''
    with get_museum_connection() as conn:
        insert_exhibits(conn, './data/exhibits/')
        insert_kiosks(conn, './data/kiosk/combined_output.csv')


if __name__ == '__main__':
    insert_data_into_rds()
