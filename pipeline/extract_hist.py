import os
from dotenv import dotenv_values
import boto3
import pandas as pd


def is_valid_exhibition_file(file_name: str) -> bool:
    '''returns true if the file is in the right format for and exhibition file'''
    return file_name.startswith('lmnh_exhibition_') and file_name.endswith('.json')


def is_valid_kiosk_file(file_name: str) -> bool:
    '''returns true if the file is in the right format for and exhibition file'''
    return file_name.startswith(
        'lmnh_hist_data_') and file_name.endswith('.csv')


def download_file(client: boto3.client, bucket: str, file_name: str) -> None:
    '''downloads a specific file from an s3 bucket'''

    if is_valid_exhibition_file(file_name):
        file_path = f"./data/exhibits/{file_name}"
    elif is_valid_kiosk_file(file_name):
        file_path = f"./data/kiosk/{file_name}"
    else:
        return

    client.download_file(bucket,
                         file_name, file_path)


def download_files_from_bucket(client: boto3.client, bucket_name: str) -> None:
    '''downloads all of the relevant files from the bucket in the client'''
    objects = client.list_objects(Bucket=bucket_name)

    for picture in objects["Contents"]:
        file_name = picture["Key"]
        download_file(client, bucket_name, file_name)


def get_s3_client(keys: dict[str, str]) -> boto3.client:
    '''gets the s3 client'''
    return boto3.client(
        "s3",
        aws_access_key_id=keys['ACCESS_KEY'],
        aws_secret_access_key=keys['SECRET_ACCESS_KEY'])


def combine_kiosk_csv():
    '''combines all the kiosk csv files into one csv file for easier importing into the database'''
    kiosk_path = './data/kiosk/'
    kiosk_dirs = os.listdir(kiosk_path)

    df_list = [
        pd.read_csv(kiosk_path + kiosk_dir)
        for kiosk_dir in kiosk_dirs
        if is_valid_kiosk_file(kiosk_dir)
    ]

    combined_df = pd.concat(df_list, axis=0, ignore_index=True)
    combined_df.to_csv(f"{kiosk_path}combined_output.csv", index=False)


def download_museum_data(keys: dict[str, str], bucket_name: str) -> None:
    '''gets all the museum data from the s3 bucket and downloads it to the data folder'''
    s3 = get_s3_client(keys)
    download_files_from_bucket(s3, bucket_name)


def download_and_combine_museum_data(keys: dict[str, str], bucket_name: str) -> None:
    '''gets all the museum data from the s3 bucket and downloads it to the data folder,
      then combines the kiosk csv files into one csv file for easier importing into the database'''
    download_museum_data(keys, bucket_name)
    combine_kiosk_csv()


if __name__ == "__main__":
    env_values = dotenv_values()
    keys = {
        'ACCESS_KEY': env_values['ACCESS_KEY'],
        'SECRET_ACCESS_KEY': env_values['SECRET_ACCESS_KEY']
    }
    download_and_combine_museum_data(keys, env_values['BUCKET_NAME'])
    combine_kiosk_csv()
