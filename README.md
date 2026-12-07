CyberShield – Phishing Detection System

CyberShield is a machine-learning-based cybersecurity project that detects potentially malicious URLs and phishing messages. It provides users with a simple web interface to scan suspicious links and messages and view their risk levels.

Features

- URL Detection: Analyzes URLs to identify potentially phishing websites.
- Message Detection: Identifies potentially suspicious or phishing messages.
- Machine Learning: Uses trained ML models and rule-based checks.
- Risk Meter: Displays a visual risk score and category.
- Explanation: Provides reasons and recommendations based on scan results.
- Responsive Website: Designed to work on laptops and mobile devices.
- No External AI API Required: Uses locally stored machine learning models.

Technologies Used

- Python
- Flask
- HTML
- CSS
- JavaScript
- Scikit-learn
- Pandas
- NumPy
- Joblib

Project Structure

cyberShield/
│
├── backend/
│   └── app.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── src/
│   ├── predict.py
│   ├── features.py
│   ├── gauge.py
│   └── train.py
│
├── models/
│   ├── url_model.joblib
│   └── message_model.joblib
│
├── data/
│   ├── urls.csv
│   ├── messages.csv
│   └── generate_datasets.py
│
├── outputs/
     
│
├── requirements.txt
├── app.py
├── cli.py
└── README.md

Requirements

- Python 3.10 or later (use a Python version compatible with the installed dependencies).
- Visual Studio Code or another code editor.
- A modern web browser.
- Required Python packages listed in "requirements.txt".

Installation and Setup

1. Clone the Repository

git clone YOUR_GITHUB_REPOSITORY_URL

Navigate into the project directory:

cd cyberShield

2. Install Dependencies

pip install -r requirements.txt

3. Start the Backend

Run the Flask backend:

python backend/app.py

The backend runs at:

http://127.0.0.1:5000/api/health

4. Start the Frontend

Open the "frontend" folder in Visual Studio Code.

Right-click "index.html" and select Open with Live Server.

The website will open in your browser, usually at:

http://127.0.0.1:5500/index.html

Accessing CyberShield on a Mobile Device

To access the website from a phone connected to the same Wi-Fi network:

1. Configure the Flask server to listen on "0.0.0.0".
2. Find your laptop's IPv4 address using:

ipconfig

3. Update the API URL in "frontend/script.js":

const API_URL = "http://YOUR_LAPTOP_IP:5000/api";

4. Configure Live Server to accept LAN connections.
5. Open the following address in your phone's browser:

http://YOUR_LAPTOP_IP:5500/index.html

Replace "YOUR_LAPTOP_IP" with your laptop's actual IPv4 address.

Important: Both devices must be connected to the same Wi-Fi network. Allow the required connections through Windows Firewall on your private network if prompted.

API Endpoints

Method| Endpoint| Description
GET| "/api/health"| Checks backend availability
POST| "/api/scan-url"| Scans a URL
POST| "/api/scan-message"| Scans a message

Example URL Scan Request

{
  "url": "https://example.com"
}

Example Message Scan Request

{
  "message": "Your account requires verification. Please check this message."
}

Machine Learning Models

CyberShield uses two trained machine learning models:

- "url_model.joblib" – Used for URL classification.
- "message_model.joblib" – Used for phishing-message classification.

The models are loaded by the backend during execution. Retraining is not required every time the application starts.

Important Notes

- Keep the trained model files inside the "models" directory.
- Install all dependencies before starting the backend.
- The Flask development server is intended for development and local testing, not public production deployment.
- Do not expose the development server directly to the public internet.
- For public deployment, configure a production WSGI server, HTTPS, and appropriate hosting settings.
- This system is a detection aid.

User Interfaces

CyberShield provides two user interfaces:

1. Streamlit Interface

The original interface is built using Streamlit and provides an interactive environment for testing the phishing detection models.

Features:

- URL phishing detection.
- Phishing message detection.
- Displays prediction results and risk levels.
- Provides an easy-to-use interface for testing the ML models.

Run Streamlit:

From the project root directory, execute:

streamlit run app.py

The application will open in your browser, usually at:

http://localhost:8501

2. Separate Web Application

CyberShield also includes a separate web application built using HTML, CSS, JavaScript, and Flask.

The Flask backend connects the frontend to the trained machine learning models through REST API endpoints.

Features:

- Modern and responsive web interface.
- URL and message scanning.
- Visual risk meter.
- Detection explanations and recommendations.
- Supports access from other devices on the same local network when configured appropriately.

Run the web application:

Start the Flask backend:

python backend/app.py

Then open "frontend/index.html" using the VS Code Live Server extension.

Application Architecture:

             CyberShield
                  |
        ----------------------
        |                    |
 Streamlit Interface    Web Interface
        |                    |
        |                HTML / CSS /
        |                JavaScript
        |                    |
        |                 Flask API
        |                    |
        ----------------------
                  |
           ML Detection Engine
                  |
          ------------------
          |                |
      URL Model       Message Model
          |                |
          ------------------
                  |
           Detection Results