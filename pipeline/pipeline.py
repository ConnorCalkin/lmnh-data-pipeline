from insert import insert_exhibits, insert_kiosks
from extract_hist import download_and_combine_museum_data
from connection import get_rds_connection
from psycopg2.extensions import connection


def pipeline(conn: connection):
    '''runs the local pipeline for downloading, combining, and inserting museum data'''
    download_and_combine_museum_data()
    execute_sql_file(conn, './pipeline/schema.sql')
    insert_exhibits(conn, './data/exhibits/')
    insert_kiosks(conn, './data/kiosk/combined_output.csv')


def execute_sql_file(conn: connection, file_path: str) -> None:
    '''executes the sql code in the file at file_path using the connection conn'''
    with open(file_path, 'r', encoding='utf-8') as f:
        sql_code = f.read()

    with conn.cursor() as cur:
        cur.execute(sql_code)
        conn.commit()


if __name__ == "__main__":
    with get_rds_connection() as conn:
        pipeline(conn)
