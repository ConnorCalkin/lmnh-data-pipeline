from datetime import datetime
from typing import Optional


def convert_to_kiosk_timestamp(value: str) -> datetime:
    '''
    returns the string as a datetime object,
    raises ValueError if in the wrong format
    raises ValueError if in the wrong times
    '''

    dt = datetime.strptime(value, '%Y-%m-%dT%H:%M:%S.%f%z')
    if not is_in_working_hours(dt):
        raise ValueError(
            f"Timestamp {value} is outside of working hours (9 am to 6 pm)")

    return dt


def is_in_working_hours(value: datetime) -> bool:
    '''
    Returns true if the time in the timestamp is between 9 am and 6 pm
    These are the hours that the museum is open, so we want to make sure that all of the kiosk data is from when the museum is open
    '''
    return 9 <= value.hour < 18


def convert_to_exhibition_id(exhibition_ids: set, value: str) -> int:
    '''
    Returns the numeric part of the exhibition id as an integer, 
    raises ValueError if the id is not in the right format
    raises ValueError if the id is not in the exhibition table
    '''
    exhibition_id = int(value)
    if exhibition_id not in exhibition_ids:
        raise ValueError(
            f"Exhibition ID {exhibition_id} not found in database")
    return exhibition_id


def convert_value_into_event_rating(val: str, type: str, valid_events: set, valid_ratings: set) -> tuple[Optional[int], Optional[int]]:
    '''
    Converts the value in the csv into an event id and a rating id
    Returns a tuple of (event_id, rating_id)
    Raises ValueError if the value is not in the right format
    Raises ValueError if the value is not a valid rating or event type
    '''
    try:
        val = int(val)
    except ValueError:
        raise ValueError(f"Value {val} is not a valid integer")

    # if the value is -1, then it is an event, otherwise it is a rating
    if val == -1:
        rating_id = None
        try:
            event_id = int(type)
        except ValueError:
            raise ValueError(f"Event ID {type} is not a valid integer")
        if event_id not in valid_events:
            raise ValueError(f"Event ID {event_id} not found in valid events")
    else:
        rating_id = val
        event_id = None
        if rating_id not in valid_ratings:
            raise ValueError(
                f"Rating ID {rating_id} not found in valid ratings")

    return event_id, rating_id


def convert_kiosk_row(row: dict, exhibition_ids: set, event_ids: set, rating_ids: set) -> dict:
    '''
    Converts the values in the row to the correct format for inserting into the database
    Raises ValueError if any of the values are not in the correct format
    '''
    converted_row = row.copy()
    converted_row['at'] = convert_to_kiosk_timestamp(row['at'])
    converted_row['site'] = convert_to_exhibition_id(
        exhibition_ids, row['site'])
    converted_row['event_id'], converted_row['rating_id'] = convert_value_into_event_rating(
        row['val'], row['type'], valid_events=event_ids, valid_ratings=rating_ids)
    return converted_row
