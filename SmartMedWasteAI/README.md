# SmartMedWaste AI: AI-Powered Biomedical Waste Identification, Segregation, Collection and Digital Tracking System

## 1. Project Overview
SmartMedWaste AI is an AI-powered biomedical waste management system designed to help hospitals identify, segregate, collect, monitor, and digitally track biomedical waste safely and efficiently. Hospitals generate different types of biomedical waste, including sharps, contaminated materials, pharmaceutical waste, recyclable materials, and general waste. Incorrect segregation, manual recordkeeping, delayed collection, and a lack of real-time monitoring can create safety risks and increase the workload of hospital staff. 

The proposed system addresses these challenges by combining artificial intelligence, computer vision, a web application, a database, collection management, and an administrative dashboard in one platform. The project is developed as a software prototype without physical IoT devices or a robot, while keeping its architecture suitable for future hardware integration.

---

## 2. Key Modules & Features

### 1. AI-Based Biomedical Waste Identification
* Hospital staff can upload an image of a waste item through the web application.
* The system processes the image and passes it to an image-classification model (e.g., EfficientNet, MobileNetV2) to predict the most likely waste category.
* Displays the predicted category and confidence score.
* Flags low-confidence predictions (< 80%) for manual human verification.

### 2. Waste Segregation Guidance
* Automated recommendation of disposal streams:
  * **Sharps**: Yellow / puncture-proof sharps container.
  * **Infectious Waste**: Designated biohazard / infectious-waste stream.
  * **Pharmaceutical Waste**: Designated pharmaceutical-waste container.
  * **Recyclable Plastic**: Approved clean-plastic recycling stream.
  * **General Waste**: General non-hazardous waste stream.
* Staff review, confirm, or correct the AI-generated result before the record is saved.

### 3. Digital Waste Record Management
* Creates digital records with unique Waste IDs (`MW-1025`, etc.), timestamps, department/location, quantities (kg), confidence score, and responsible operator.
* Search, filter by category/department/status, and paginate records.
* Export records to CSV for auditing.

### 4. Biomedical Waste Collection Tracking
* Coordinates pickup operations across hospital wards (ICU, Emergency, Pharmacy, Lab, etc.).
* Track statuses: `Pending`, `Requires Review`, `Verified`, `Collected`.
* Task assignments with priority levels and collection deadlines.

### 5. Hospital Analytics & Dashboard
* Real-time metrics: Total waste collected, pending collections, AI classification accuracy, active alerts.
* Category distribution charts and 7-day collection trends.
* Departmental waste contribution breakdowns.

### 6. Alerts & Notifications
* Real-time notification system for critical events (e.g., container capacity > 90%, overdue collections, low-confidence AI flags).
* Status tracking (`Active`, `Resolved`) with audit log timestamps.

### 7. User Roles & Security
* Role-based access control for Administrators, Collection Operators, and Medical Staff.
* Session management and activity logging.

---

## 3. Technology Stack & IoT Architecture

* **Frontend:** HTML5, CSS3 (Modern Flexbox/Grid, Responsive Clinical UI), Vanilla JavaScript (Modular ES6+)
* **IoT Edge Simulation:** Virtual hospital smart bins with Ultrasonic HC-SR04 depth sensor, Load-cell digital scale, and Servo lid actuators
* **IoT Gateway & Backend:** Python FastAPI, Uvicorn asynchronous REST server
* **AI Computer Vision:** MobileNetV2 deep convolutional neural network for automated biomedical waste classification
* **Database:** SQLite3 normalized relational database (`records`, `iot_bins`, `collections`, `alerts`, `users`)
* **Export & Reporting:** Real-time CSV audit logging stream

---

## 4. Running the Project Locally

### Prerequisites
* Python 3.x installed on your system.

### Quick Start
1. Navigate to the project directory:
   ```bash
   cd SmartMedWasteAI
   ```
2. Start the application server:
   ```bash
   python server.py
   ```
3. Open your browser and visit:
   ```
   http://localhost:8000
   ```
   The hospital waste scanner and digital log are ready immediately.

---

## 5. Live Collaboration with VS Code Live Share
1. Open the project folder in **VS Code**.
2. Open the **Live Share** extension from the sidebar.
3. Click **Share (Read/Write)**.
4. Copy the invitation link and send it to your team for real-time collaborative editing.
5. Under **Shared Servers**, share port `8000` so collaborators can also preview the running website in their browser.
