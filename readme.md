
# Power BI Report Exporter to OneDrive

This script exports a Power BI report as a PDF and saves it to a specified OneDrive folder using Microsoft Graph API.

## 🔧 Features

- Authenticates with Microsoft Power BI and Graph API using MSAL
- Exports a Power BI report as PDF
- Saves the exported PDF to a OneDrive-synced local folder
- Logs progress and errors


## 🛠️ Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-repo-directory>
````

---

### 2. Install Dependencies

Make sure you have Python 3.10+ installed.

```bash
pip install -r requirements.txt
```

---

### 3. Create `.env` File

Create a `.env` file in the root directory with the following content:

```env
# MSAL Auth
CLIENT_ID=your-client-id
CLIENT_SECRET=your-client-secret
TENANT_ID=your-tenant-id

# Power BI
WORKSPACE_ID=your-workspace-id
REPORT_ID=your-report-id

# OneDrive Upload Path (local path synced with OneDrive)

ONEDRIVE_UPLOAD_PATH=./ExportedReport.pdf

# ======================= REPORT PARAMETER CONFIGURATION =======================
# PARAM_NAMES  - Comma-separated list of parameter names in the RDL report
# PARAM_VALUES - Comma-separated list of corresponding values for each parameter
# PARAM_TYPES  - Comma-separated list of data types for each parameter value
#
# Supported PARAM_TYPES:
#   - String   → For text values (e.g., "Region", "Status")
#   - Integer  → For whole numbers (e.g., year, ID)
#   - Float    → For decimal numbers
#   - Boolean  → For true/false values (accepted: true, false, 1, 0, yes, no)
#
# All three lists must be in the same order and have the same number of items.
# ===============================================================================

PARAM_NAMES=OfficeType
PARAM_VALUES=Affiliate
PARAM_TYPES=String

```
---
## 🔄 How It Works

1. **Load Environment Variables**

   * The script reads configuration details (client credentials, workspace/report IDs, etc.) from the `.env` file.

2. **Authentication via MSAL**

   * Uses the **Microsoft Authentication Library (MSAL)** to obtain **access tokens** for:

     * **Power BI REST API** (`https://analysis.windows.net/powerbi/api/.default`)
     * **Microsoft Graph API** (`https://graph.microsoft.com/.default`)

3. **Trigger Power BI Export**

   * Sends a request to the Power BI REST API `ExportTo` endpoint to generate a PDF of the specified report.
   * If **report parameters** are provided in `.env`, they are applied to the export request.

4. **Handle API Rate Limits**

   * If the API responds with a `429 Too Many Requests` status, the script automatically waits (`Retry-After` header) and retries.

5. **Poll for Export Completion**

   * Keeps checking the export job status until it is marked as **Succeeded** or **Failed**.

6. **Download the PDF File**

   * Once the export is complete, the script downloads the file directly from the export’s resource location.

7. **Save to OneDrive Folder**

   * Saves the PDF locally in the OneDrive sync folder (`ONEDRIVE_UPLOAD_PATH` from `.env`) with a timestamped filename.
   * OneDrive automatically uploads the file to the cloud.

8. **Logging**

   * Every major step is logged to the console with timestamps for easier debugging.


---

## 📝 Usage

Run the main script:

```bash
python main.py
```

---

## 📂 Project Structure

```
├── main.py                 # Main script to run the export logic
├── auth.py                 # Handles MSAL authentication
├── powerbi_export.py       # Contains the export_report function
├── logger.py               # Configures logging
├── .env                    # Your environment variables (excluded from git)
├── requirements.txt        # Python dependencies
```

---

## 🧪 Sample Output

* PDF will be exported to the path defined in `.env` (e.g., `./ExportedReport.pdf`).
* Log output:

  ```
   INFO - === Power BI Export Script Started ===
   INFO - Acquiring access tokens for Power BI and OneDrive APIs...
   INFO - Requesting access token for scopes: ['https://analysis.windows.net/powerbi/api/.default']
   INFO - Access token retrieved successfully.
   INFO - Requesting access token for scopes: ['https://graph.microsoft.com/.default']
   INFO - Access token retrieved successfully.
   INFO - Access tokens acquired successfully.
   INFO - Starting export of Power BI report...
   INFO - Export in progress. Retrying in 30 seconds...
   INFO - Export completed successfully: Agent Office Count
   INFO - Report 'Agent Office Count' exported successfully.
   INFO - Saving exported PDF to OneDrive sync folder...
   INFO - PDF saved locally at: /home/umair-rinde/codes/powerbi_to_onedrive/Agent Office Count_20250808_122009.pdf
   INFO - === Process completed successfully ===

  ```

---

## ✅ Requirements

* A registered Azure App with appropriate API permissions:

  * Power BI Service → `Tenant.Read.All`, `Report.Read.All`
  * Microsoft Graph → `Files.ReadWrite.All`

---

## 👨‍💻 Author

* \[Umair Rinde]
* GitHub: \[Umair-Rinde]



