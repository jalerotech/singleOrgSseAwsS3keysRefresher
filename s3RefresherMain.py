import json
import logging
import os
import sys
import time
from datetime import datetime
from dotenv import load_dotenv
from checkCurrentKeyExpiry import isCurrentKeyPresent
from refreshS3BucketKeys import refreshS3Key
from refresherBlobClass import RefresherBlob as rB

logging.basicConfig(
    format='%(asctime)s %(levelname)s %(message)s',
    level=logging.DEBUG,
    datefmt='%Y-%m-%d %H:%M:%S')

logger = logging.getLogger('runS3KeyRefresher')

def runS3KeyRefresher(API_KEY_ID, API_KEY, PRODUCT):
    """
    Runs the main program with the authentication information and platform information.
    :param API_KEY_ID: API key ID from Umbrella/Secure Access Dashboard
    :param API_KEY: API key from Umbrella/Secure Access Dashboard
    :param PRODUCT: UMB (Umbrella) or SSE (Secure Access)
    :return:
    """
    while True:
        logger.info(f"Running the S3 Key refresher for product type: {PRODUCT}.")
        file_path = "resData.json"
        today = datetime.now()
        try:
            creation_date, keyId = isCurrentKeyPresent()
            if creation_date:
                logger.info(f"S3 Key '{keyId}' is present in the resData.json file.")
                created_at = datetime.fromisoformat(creation_date)
                age_in_days = (today - created_at).days
                if age_in_days < 89:
                    logger.info(f"Current Key with the ID {keyId} is still valid and less than 90 days old \n ")
                    logger.info(f"Not yet time to refresh S3 bucket key.")
        except TypeError as te:
            logger.info(f"Function 'isCurrentKeyPresent()' returned nothing, meaning that the resData.json file is empty.")
            logger.info(
                "S3 Bucket Key refresher running for the first time, so no current date of key creation on memory.")
            resp = refreshS3Key(API_KEY_ID, API_KEY, product)
            res_data = {
                "Old Key": resp['oldKeyId'],
                "Current Key ID": resp['currentKeyId'],
                "Secret Access Key": resp['secretAccessKey'],
                "Creation Timestamp": resp['keyCreationDate']
            }
            try:
                with open(file_path, 'r') as file:
                    data = json.load(file)
                    if data:
                        data = {"key_creation_date": resp['keyCreationDate'],
                                     "key_id": resp['currentKeyId'],
                                     "key_secret": resp['secretAccessKey']}
                        with open(file_path, 'w') as f:
                            logger.info(f"Updating 'resData' with keyCreationDate data.")
                            json.dump(data, f, indent=4)
                            logger.info(f"Current Bucket Key data: \n {data}")
                    else:
                        data.update(
                            {
                                "key_creation_date": resp['keyCreationDate'],
                                "key_id": resp['currentKeyId'],
                                "key_secret": resp['secretAccessKey']
                            }
                        )
                        with open(file_path, 'w') as f:
                            logger.info(f"Updating 'resData' with keyCreationDate data.")
                            json.dump(data, f, indent=4)
                            logger.info(f"Current Bucket Key data: \n {data}")
            except  json.JSONDecodeError:
                logger.info(f"File 'resData.json' is empty.")
                logger.info(f"Initializing with empty dict.")
                data = {
                    "key_creation_date": resp['keyCreationDate'],
                    "key_id": resp['currentKeyId'],
                    "key_secret": resp['secretAccessKey']
                }
                with open(file_path, 'w') as f:
                    logger.info(f"Updating 'resData' with keyCreationDate data.")
                    json.dump(data, f, indent=4)
                    logger.info(f"Current Bucket Key data: \n {data}")
            logger.info(f"Result: \n {res_data}")
        time.sleep(rB().polling_interval)


if __name__ == "__main__":
    logger.info('Getting user to provide the API key and secret')

    # Try to get from command-line arguments first, then fall back to environment variables
    if len(sys.argv) == 4:
        api_key_id = sys.argv[1]
        api_key_secret = sys.argv[2]
        product = sys.argv[3]
        logger.info("Using command-line arguments")
    else:
        # Fall back to environment variables
        env_path = 'authkey.env'
        if os.path.exists(env_path):
            load_dotenv(env_path)
        api_key_id = os.getenv("KEY_ID")
        api_key_secret = os.getenv("API_SECRET")
        product = os.getenv("PRODUCT")

    if not api_key_id or not api_key_secret or not product:
        logger.error("Missing required parameters!")
        logger.error("Usage: s3RefresherMain <API_Key_ID> <API_Secret> <Product>")
        logger.error("  or set KEY_ID, API_SECRET, and PRODUCT environment variables")
        sys.exit(1)

    logger.info(f"Using API Key ID: {api_key_id}")
    logger.info(f"Product: {product}")
    runS3KeyRefresher(api_key_id, api_key_secret, product)

