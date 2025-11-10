import logging
import json
from json import JSONDecodeError

logging.basicConfig(
    format='%(asctime)s %(levelname)s %(message)s',
    level=logging.DEBUG,
    datefmt='%Y-%m-%d %H:%M:%S')

def isCurrentKeyPresent():
    """
    Checks if the there's already a key in the resData.json file and produces the creation date and key id,
    otherwise it returns None.
    :return:
    """
    logger = logging.getLogger('isCurrentKeyPresent')
    file_path = "resData.json"
    try:
        try:
            with open(file_path, 'r') as file:
                data = json.load(file)
                if data and data.get('key_creation_date'):
                    current_key_creation_date = data['key_creation_date']
                    current_key_id = data['key_id']
                    logger.info(f"Returning current S3 Key creation date -> {current_key_creation_date}")
                    return current_key_creation_date, current_key_id
        except JSONDecodeError as je:
            logger.info(f"File {file_path} is empty, so nothing to return by 'isCurrentKeyPresent()' function.")
            return None
    except Exception as e:
        logger.info(f"Something failed with error {e.args} while running 'isCurrentKeyPresent'")
        return None