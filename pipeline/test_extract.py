# pylint: skip-file

from unittest.mock import MagicMock
from pipeline.extract_hist import download_file


class Test_Download_File:
    def test_download_file_calls_s3_correctly_exhibit(self):
        # 1. Setup: Create a mock client
        mock_client = MagicMock()
        bucket = "test-bucket"
        file_name = "lmnh_exhibition_test.json"
        expected_path = "./data/exhibits/lmnh_exhibition_test.json"

        # 2. Execute: Call the function with the mock
        download_file(mock_client, bucket, file_name)

        # 3. Assert: Check if the internal method was called with specific arguments
        mock_client.download_file.assert_called_once_with(
            bucket,
            file_name,
            expected_path
        )

    def test_download_file_calls_s3_correctly_kiosk(self):
        # 1. Setup: Create a mock client
        mock_client = MagicMock()
        bucket = "test-bucket"
        file_name = "lmnh_hist_data_test.csv"
        expected_path = "./data/kiosk/lmnh_hist_data_test.csv"

        # 2. Execute: Call the function with the mock
        download_file(mock_client, bucket, file_name)

        # 3. Assert: Check if the internal method was called with specific arguments
        mock_client.download_file.assert_called_once_with(
            bucket,
            file_name,
            expected_path
        )

    def test_download_file_not_calls_s3(self):
        # 1. Setup
        mock_client = MagicMock()
        bucket = "test-bucket"
        invalid_file = "not_a_data_file.txt"  # Does not match .json or .csv rules

        # 2. Execute
        download_file(mock_client, bucket, invalid_file)

        # 3. Assert
        # This verifies that s3.download_file was never reached
        mock_client.download_file.assert_not_called()
