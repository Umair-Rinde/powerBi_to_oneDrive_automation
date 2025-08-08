import requests

def upload_to_onedrive(access_token, pdf_data, upload_path):
    url = f"https://graph.microsoft.com/v1.0/me/drive/root:{upload_path}:/content"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/pdf"
    }
    response = requests.put(url, headers=headers, data=pdf_data)
    if response.status_code in [200, 201]:
        return response.json()
    raise Exception(f"Upload failed: {response.text}")
