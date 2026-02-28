'''handles getting any connections to databases'''
import json

from botocore.exceptions import ClientError
import boto3
import psycopg2

MUSEUM_DB_NAME = 'museum'


def get_rds_connection():
    '''gets a connection to the rds database'''
    environ = get_secret()
    return psycopg2.connect(
        user=environ["DATABASE_USERNAME"],
        password=environ["DATABASE_PASSWORD"],
        host=environ["DATABASE_HOST"],
        port=environ["DATABASE_PORT"],
        database=environ["DATABASE_NAME"]
    )


def execute_get(conn, query: str, params: tuple = None):
    '''executes a get query on the database using the connection conn'''
    with conn.cursor() as cur:
        cur.execute(query, params)
        return cur.fetchall()


def get_museum_connection():
    '''gets a connection to the local museum database'''
    return psycopg2.connect(dbname=MUSEUM_DB_NAME)


def get_secret():
    '''
    gets all of the secrets from the secrets manager
      and returns them as a dictionary
    '''
    secret_name = "c22-connor-app-secrets"
    region_name = "eu-west-2"

    # Create a Secrets Manager client
    session = boto3.session.Session()
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        get_secret_value_response = client.get_secret_value(
            SecretId=secret_name
        )
    except ClientError as e:
        # For a list of exceptions thrown, see
        # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
        raise e

    secret = get_secret_value_response['SecretString']
    return json.loads(secret)
