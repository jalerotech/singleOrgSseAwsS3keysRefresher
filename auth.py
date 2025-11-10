import json
import requests
from requests.auth import HTTPBasicAuth
import logging
import base64
from refresherBlobClass import RefresherBlob as rB

logging.basicConfig(
    format='%(asctime)s %(levelname)s %(message)s',
    level=logging.DEBUG,
    datefmt='%Y-%m-%d %H:%M:%S')

def getAccessToken(api_key_id, api_key, product):
    """
    Creates the access token string using the API KEY ID and API KEY provided.
    :param product: Secure access or Umbrella
    :param api_key_id: API KEY ID
    :param api_key: API KEY
    :return: access_token str
    """

    logger = logging.getLogger('getAccessToken')
    logger.info('Generating Auth Token using API key.')
    auth_data = HTTPBasicAuth(api_key_id, api_key)
    # resp = _retAuth(_retAuthUrl(product['platform']), auth_data)
    resp = _retAuth(_retAuthUrl(product), auth_data)
    access_token = ''
    validity = ''
    try:
        access_token = resp["access_token"]
        validity = resp["expires_in"]
    except KeyError as e:
        logger.info(f"Error occurred as  -> {e.args}")

    # Additional data to present to the user about their org and potentially the rights associated with their API key.
    # parses out the part of the JWT containing the access token and then create a list by splitting
    # the string using the dot marker.
    if access_token:
        org_from_access_token = access_token.split('.')[1]

        # Padding is required here to avoid getting incorrect padding error from the base64 decoding
        padded_org_from_access_token = f'{org_from_access_token}{"=="}'

        # Decoding the parsed data from base64 string to dict
        org_from_access_token_decoded = json.loads(base64.b64decode(padded_org_from_access_token).decode('utf-8'))
        org_id = org_from_access_token_decoded['sub'].split("/")[1]

        logger.info(f'Access Token created successfully.')
        logger.info(f'Note that the token created is valid for {validity} seconds.')
        logger.info(f'The Access token is associated with your org ID => {org_id}')

        return access_token, org_id

def _retAuth(authurl, auth_data):
    logger = logging.getLogger("_retAuth")
    try:
        re = requests.get(url=authurl, auth=auth_data, data=None)
        resp = re.json()
        return resp
    except Exception as e:
        logger.info(f"Request Failed with error -> {e.args}")

def _retAuthUrl(platform):
    if platform == 'UMB':
        return rB().umb_auth_url
    else:
        return rB().sse_auth_url

if __name__ == "__main__":
    key_id = ''
    key = ''
    plat = ''
    getAccessToken(key_id, key, plat)
