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

## 3. Technology Stack

* **Frontend:** HTML5, CSS3 (Modern Flexbox/Grid, Responsive Design), Vanilla JavaScript (Modular ES6+)
* **Local Server / Backend Simulation:** Python 3 HTTP Server (`http.server`) / FastAPI integration ready
* **AI Architecture:** MobileNetV2 / EfficientNet transfer learning for multi-class biomedical waste classification
* **Export & Reporting:** Client-side CSV generation & reporting engine

---

## 4. Running the Project Locally

### Prerequisites
* Python 3.x installed on your system.

### Quick Start
1. Clone or extract the repository.
2. Navigate to the project directory:
   ```bash
   cd SmartMedWasteAI
   ```
3. Start the local HTTP server:
   ```bash
   python -m http.server 8000
   ```
4. Open your browser and visit:
   ```
   http://localhost:8000
   ```
5. Click **"Explore demo dashboard"** or sign in with:
   * **Email:** `admin@hospital.com`
   * **Password:** `demo123`

---

## 5. Live Collaboration with VS Code Live Share
1. Open the project folder in **VS Code**.
2. Open the **Live Share** extension from the sidebar.
3. Click **Share (Read/Write)**.
4. Copy the invitation link and send it to your team for real-time collaborative editing.
5. Under **Shared Servers**, share port `8000` so collaborators can also preview the running website in their browser.
