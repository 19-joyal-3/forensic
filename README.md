# ShieldPro — Insurance Fraud Detection System

ShieldPro is a modern, AI-powered insurance fraud detection system with a geospatial intelligence dashboard. It utilizes XGBoost models and neural risk assessment to identify anomalies in insurance claims across Kerala and other regions.

## Features

-   **Geospatial Surveillance**: Interactive map showing claim locations and risk density.
-   **Neural Risk Audit**: Automated AI-driven forensic scans for insurance claims.
-   **PDF Ingestion**: Automatic extraction of claim details from forensic reports.
-   **Intelligence Hub**: Advanced analytics dashboard with risk distribution visualizations.
-   **Audit Ledger**: Secure history of all scans with integrity validation hashes.
-   **Dynamic Theme**: Seamlessly toggle between Light Clarity and Dark Intensity modes.

## Tech Stack

-   **Backend**: Flask, SQLAlchemy, XGBoost, Scikit-learn
-   **Frontend**: Tailwind CSS, Leaflet.js, Chart.js, Nike-inspired Minimalist Design
-   **Artifacts**: PDF Report Generation (FPDF)

## Setup and Installation

1.  **Clone the Repository**:
    ```bash
    git clone <repository-url>
    cd insurance-fraud-detection
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**:
    ```bash
    python shield.py
    ```

4.  **Access the Dashboard**:
    Open your browser and navigate to `http://127.0.0.1:5000`.
    - **Default Admin Login**: `admin` / `admin123`

## Usage

1.  **Dashboard**: Overview of total scans and anomalies.
2.  **New Scan**: Click "Initialize Scan" to manually input data or upload a PDF claim.
3.  **Intelligence**: View aggregate risk probability and system integrity.
4.  **Reports**: Download certified forensic reports for any audit entry.

## Deployment

The project is designed for easy deployment. Ensure your hosting environment supports Python and installs dependencies from `requirements.txt`.
