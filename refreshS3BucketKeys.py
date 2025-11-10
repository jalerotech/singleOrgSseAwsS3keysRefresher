import requests
import logging
from auth import getAccessToken
from refresherBlobClass import RefresherBlob as rB

logging.basicConfig(
    format='%(asctime)s %(levelname)s %(message)s',
    level=logging.DEBUG,
    datefmt='%Y-%m-%d %H:%M:%S')

def refreshS3Key(API_KEY_ID, API_KEY, platform):
    logger = logging.getLogger(__name__)
    access_token = getAccessToken(API_KEY_ID, API_KEY, platform)
    if access_token:
        headers = {
            "Accept": "application/json",
            "Authorization": f"Bearer {access_token[0]}"
        }

        payload = '''{}'''
        response = requests.request('POST', _retKeyRefreshUrl(platform), headers=headers, data=payload)
        logger.info(f"Getting access_token.")
        if response.status_code == 200:
            return response.json()
        if response.status_code == 500:
            return response.json()['error']
        else:
            return response.json()

def _retKeyRefreshUrl(platform):
    if platform == "UMB":
        return rB().umb_key_rotate_ep
    else:
        return rB().sse_key_rotate_ep
