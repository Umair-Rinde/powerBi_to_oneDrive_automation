from msal import ConfidentialClientApplication
import os
from dotenv import load_dotenv
import logging

# Load environment variables from .env file
load_dotenv()

def get_access_token(scopes):
    """
    Retrieve an access token for the specified scopes using
    client credentials with Microsoft Authentication Library (MSAL).
    """
    logging.info(f"Requesting access token for scopes: {scopes}")

    # Create an MSAL Confidential Client Application instance
    app = ConfidentialClientApplication(
        client_id=os.getenv("CLIENT_ID"),
        authority=f"https://login.microsoftonline.com/{os.getenv('TENANT_ID')}",
        client_credential=os.getenv("CLIENT_SECRET")
    )

    # Acquire token using client credentials
    result = app.acquire_token_for_client(scopes=scopes)

    if "access_token" in result:
        logging.info("Access token retrieved successfully.")
        return result["access_token"]

    # If no token is returned, raise an exception
    logging.error(f"Failed to acquire access token: {result}")
    raise Exception(f"Auth Error: {result}")
