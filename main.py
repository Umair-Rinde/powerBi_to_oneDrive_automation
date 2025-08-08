from auth import get_access_token
from powerbi_export import export_report
from logger import setup_logger
import os
from dotenv import load_dotenv
import logging
from datetime import datetime

# Generate timestamp for file naming
timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

# Load environment variables from .env file
load_dotenv()

# Configure logging
setup_logger()

if __name__ == "__main__":
    try:
        logging.info("=== Power BI Export Script Started ===")

        # Step 1: Acquire tokens for Power BI and OneDrive
        logging.info("Acquiring access tokens for Power BI and OneDrive APIs...")
        powerbi_token = get_access_token(["https://analysis.windows.net/powerbi/api/.default"])
        graph_token = get_access_token(["https://graph.microsoft.com/.default"])
        logging.info("Access tokens acquired successfully.")

        # Step 2: Export the Power BI report to PDF
        logging.info("Starting export of Power BI report...")
        pdf_data = export_report(
            powerbi_token,
            os.getenv("WORKSPACE_ID"),
            os.getenv("REPORT_ID")
        )
        logging.info(f"Report '{pdf_data['report_name']}' exported successfully.")

        # Step 3: Save the PDF file locally to OneDrive sync folder
        logging.info("Saving exported PDF to OneDrive sync folder...")
        output_path = os.getenv("ONEDRIVE_UPLOAD_PATH")
        file_path = os.path.join(output_path, f"{pdf_data['report_name']}_{timestamp}.pdf")
        
        with open(file_path, "wb") as f:
            f.write(pdf_data["data"])
        
        logging.info(f"PDF saved locally at: {file_path}")
        logging.info("=== Process completed successfully ===")

    except Exception as e:
        logging.error(f"Process failed: {str(e)}", exc_info=True)
