import logging

class RefresherBlob:

    logger = logging.getLogger('RefresherBlob')

    def __init__(self):

        self.sse_auth_url = 'https://api.sse.cisco.com/auth/v2/token'
        self.umb_auth_url = 'https://api.umbrella.com/auth/v2/token'
        self.umb_key_rotate_ep = 'https://api.umbrella.com/admin/v2/iam/rotateKey'
        self.sse_key_rotate_ep = 'https://api.sse.cisco.com/admin/v2/iam/rotateKey'
        self.list_child_orgs_url = "https://api.umbrella.com/admin/v2/managed/customers"

        # Polling interval:
        self.polling_interval = 120