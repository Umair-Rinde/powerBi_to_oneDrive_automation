import requests
import time
import os
import logging
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def cast_value(value, type_str):
    """
    Cast a string value to the given type (integer, boolean, float, string).
    """
    type_str = type_str.lower()
    if type_str == "integer":
        return int(value)
    elif type_str == "boolean":
        return value.lower() in ["true", "1", "yes"]
    elif type_str == "float":
        return float(value)
    else:
        return value

def safe_request(method, url, headers=None, json=None):
    """
    Make an HTTP request and handle 429 (rate limit) responses automatically.
    """
    while True:
        resp = requests.request(method, url, headers=headers, json=json)
        if resp.status_code == 429:
            retry_after = int(resp.headers.get("Retry-After", 60))
            logging.warning(f"Rate limit hit. Waiting {retry_after} seconds before retry...")
            time.sleep(retry_after)
            continue
        return resp

def export_report(access_token, workspace_id, report_id):
    """
    Export a Power BI report to PDF with optional parameters.
    Handles API rate limits automatically.
    """
    url = f"https://api.powerbi.com/v1.0/myorg/groups/{workspace_id}/reports/{report_id}/ExportTo"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Load optional parameters from environment variables
    param_names = os.getenv("PARAM_NAMES")
    param_values = os.getenv("PARAM_VALUES")
    param_types = os.getenv("PARAM_TYPES")

    # Prepare and send export request
    if param_names and param_values and param_types:
        names = param_names.split(",")
        values = param_values.split(",")
        types = param_types.split(",")

        if not (len(names) == len(values) == len(types)):
            raise Exception("Mismatch in PARAM_NAMES, PARAM_VALUES, and PARAM_TYPES count")

        parameters = [
            {"name": name, "value": cast_value(value, typ)}
            for name, value, typ in zip(names, values, types)
        ]

        response = safe_request("POST", url, headers=headers, json={
            "format": "PDF",
            "paginatedReportConfiguration": {
                "parameterValues": parameters
            }
        })
    else:
        response = safe_request("POST", url, headers=headers, json={"format": "PDF"})

    if response.status_code != 202:
        raise Exception(f"Export failed ({response.status_code}): {response.text}")

    export_url = response.headers.get("Location") or response.headers.get("Content-Location")
    if not export_url:
        raise Exception("Export URL not found.")

    # Poll until export completes
    while True:
        poll_response = safe_request("GET", export_url, headers=headers)

        if poll_response.status_code == 202:
            retry_after = int(poll_response.headers.get("Retry-After", 10))
            logging.info(f"Export in progress. Retrying in {retry_after} seconds...")
            time.sleep(retry_after)
            continue

        elif poll_response.status_code == 200:
            export_metadata = poll_response.json()

            if export_metadata.get("status") == "Succeeded":
                file_url = export_metadata.get("resourceLocation")
                if not file_url:
                    raise Exception("Export succeeded but no file URL returned.")

                file_response = safe_request("GET", file_url, headers=headers)
                if file_response.status_code == 200:
                    logging.info(f"Export completed successfully: {export_metadata.get('reportName', 'report')}")
                    return {
                        "data": file_response.content,
                        "report_name": export_metadata.get("reportName", "report")
                    }
                else:
                    raise Exception(f"Failed to download PDF ({file_response.status_code}): {file_response.text}")

            elif export_metadata.get("status") in ["Failed", "Cancelled"]:
                raise Exception(f"Export status: {export_metadata.get('status')}, details: {export_metadata.get('error', 'No error details provided')}")

            else:
                logging.info("Export still processing. Waiting 5 seconds...")
                time.sleep(5)

        else:
            raise Exception(f"Polling error ({poll_response.status_code}): {poll_response.text}")
