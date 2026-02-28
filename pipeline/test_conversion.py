import pytest
from datetime import datetime, timezone
from conversion import convert_kiosk_row, convert_to_exhibition_id, convert_to_kiosk_timestamp, convert_value_into_event_rating, is_in_working_hours


class TestTimestampConversion:
    def test_convert_to_kiosk_timestamp(self):
        assert convert_to_kiosk_timestamp(
            '2026-02-27T17:41:08.297629+00:00') == datetime(2026, 2, 27, 17, 41, 8, 297629, tzinfo=timezone.utc)
        assert convert_to_kiosk_timestamp(
            '2026-02-27T09:00:00.000000+00:00') == datetime(2026, 2, 27, 9, 0, 0, 0, tzinfo=timezone.utc)

    def test_convert_to_kiosk_timestamp_raises_value_error_format(self):
        with pytest.raises(ValueError):
            convert_to_kiosk_timestamp("2023-01-01 12:00:00")
        with pytest.raises(ValueError):
            convert_to_kiosk_timestamp("2023-01-01T12:00:00")
        with pytest.raises(ValueError):
            convert_to_kiosk_timestamp("2023-01-01T12:00:00Z ")

    def test_convert_to_kiosk_timestamp_raises_value_error_outside_working_hours(self):
        with pytest.raises(ValueError):
            convert_to_kiosk_timestamp("2023-01-01T08:59:59Z")
        with pytest.raises(ValueError):
            convert_to_kiosk_timestamp("2023-01-01T18:00:01Z")

    def test_is_in_working_hours(self):
        assert is_in_working_hours(datetime(2023, 1, 1, 9, 0, 0))
        assert is_in_working_hours(datetime(2023, 1, 1, 17, 59, 59))
        assert not is_in_working_hours(datetime(2023, 1, 1, 8, 59, 59))
        assert not is_in_working_hours(datetime(2023, 1, 1, 18, 0, 0))


class TestEventRatingConversion:
    def test_convert_value_into_event_rating(self):
        assert convert_value_into_event_rating(
            "-1", "1", valid_events={1, 2, 3}, valid_ratings={1, 2, 3}) == (1, None)
        assert convert_value_into_event_rating(
            "2", "0", valid_events={1, 2, 3}, valid_ratings={1, 2, 3}) == (None, 2)

    def test_convert_value_into_event_rating_raises_value_error_invalid_integer(self):
        with pytest.raises(ValueError):
            convert_value_into_event_rating("abc", "0", valid_events={
                                            1, 2, 3}, valid_ratings={1, 2, 3})
        with pytest.raises(ValueError):
            convert_value_into_event_rating("1.5", "0", valid_events={
                                            1, 2, 3}, valid_ratings={1, 2, 3})

    def test_convert_value_into_event_rating_raises_value_error_invalid_event_or_rating(self):
        with pytest.raises(ValueError):
            convert_value_into_event_rating(
                "-1", "4", valid_events={1, 2, 3}, valid_ratings={1, 2, 3})
        with pytest.raises(ValueError):
            convert_value_into_event_rating(
                "4", "0", valid_events={1, 2, 3}, valid_ratings={1, 2, 3})


class TestExhibitionIdConversion:
    def test_convert_to_exhibition_id(self):
        assert convert_to_exhibition_id({1, 2, 3}, "1") == 1
        assert convert_to_exhibition_id({1, 2, 3}, "2") == 2

    def test_convert_to_exhibition_id_raises_value_error_invalid_integer(self):
        with pytest.raises(ValueError):
            convert_to_exhibition_id({1, 2, 3}, "abc")
        with pytest.raises(ValueError):
            convert_to_exhibition_id({1, 2, 3}, "1.5")

    def test_convert_to_exhibition_id_raises_value_error_not_in_database(self):
        with pytest.raises(ValueError):
            convert_to_exhibition_id({1, 2, 3}, "4")


class TestRowConversion:
    def test_convert_kiosk_row_valid_row_event(self):
        row = {
            "at": "2026-02-27T17:41:08.297629+00:00",
            "site": "1",
            "type": "1",
            "val": "-1"
        }
        exhibition_ids = {1, 2, 3}
        event_ids = {1, 2, 3}
        rating_ids = {1, 2, 3}
        converted_row = convert_kiosk_row(
            row, exhibition_ids, event_ids, rating_ids)
        assert converted_row['at'] == datetime(
            2026, 2, 27, 17, 41, 8, 297629, tzinfo=timezone.utc)
        assert converted_row['site'] == 1
        assert converted_row['event_id'] == 1
        assert converted_row['rating_id'] is None

    def test_convert_kiosk_row_valid_row_rating(self):
        row = {
            "at": "2026-02-27T17:41:08.297629+00:00",
            "site": "1",
            "type": None,
            "val": "3"
        }
        exhibition_ids = {1, 2, 3}
        event_ids = {1, 2, 3}
        rating_ids = {1, 2, 3}
        converted_row = convert_kiosk_row(
            row, exhibition_ids, event_ids, rating_ids)
        assert converted_row['at'] == datetime(
            2026, 2, 27, 17, 41, 8, 297629, tzinfo=timezone.utc)
        assert converted_row['site'] == 1
        assert converted_row['event_id'] == None
        assert converted_row['rating_id'] == 3
