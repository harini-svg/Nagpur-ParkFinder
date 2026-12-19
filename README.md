# Nagpur ParkFinder 🚗
### Find parking in Nagpur's side lanes

Nagpur ParkFinder is a smart parking discovery and availability reporting platform designed to help drivers identify potential parking opportunities in the side lanes of Nagpur.

The project focuses on reducing the time spent searching for parking by making mapped side-lane information, parking suitability details and community-reported availability easier to access.

## 🎯 Problem Statement

Busy areas of Nagpur, including Sitabuldi, Dharampeth and Sadar, experience parking congestion on main roads. Meanwhile, drivers may be unaware of potential parking opportunities in nearby side lanes.

Nagpur ParkFinder aims to make these potential locations more discoverable through a map-based web application.

## 💡 Proposed Solution

The platform provides an interactive dashboard that displays mapped side lanes and their parking-related information. Users can search for a lane, inspect its details and submit parking availability reports.

Availability is calculated using recent reports, helping users make more informed parking decisions.

## ✨ Key Features

- **Interactive Map:** Displays real OpenStreetMap-based road and side-lane geometries.
- **Lane Search:** Search for a lane using its unique lane ID.
- **Parking Availability:** Displays green, orange, red and grey availability indicators.
- **Parking Reports:** Allows users to report availability, vehicle type and parking duration.
- **GPS Verification:** Live reporting checks the user's location against the selected lane.
- **Availability Prediction:** Provides an estimated likelihood of finding parking.
- **Historical Trends:** Displays parking availability trends.
- **Parking Information:** Shows lane suitability, mapped parking information and legal-status information where available.

## 🗺️ Data and Mapping

The project uses OpenStreetMap data to extract road networks and identify candidate side-lane segments in the Sitabuldi area of Nagpur.

Data processing produced:

- 846 extracted road segments.
- 574 candidate side-lane segments.
- 10 mapped parking features.

The processed lane inventory is validated for unique IDs and valid geometries.

**Important data limitation:** A mapped road or side lane does not automatically mean parking is permitted there. Legal parking status is unknown unless independently verified. Availability reports are community-submitted and should not be interpreted as guaranteed parking spaces.

## 🛠️ Technology Stack

**Frontend**
- React
- JavaScript
- CSS
- React Leaflet
- Leaflet
- OpenStreetMap

**Backend**
- Python
- FastAPI
- Pydantic
- Uvicorn

**Data and Storage**
- OpenStreetMap
- GeoJSON
- CSV
- SQLite

## 🏗️ Project Structure

```text
Nagpur_ParkFinder/
│
├── backend/
│   ├── main.py
│   ├── database.py
│   ├── gps_validation.py
│   ├── models.py
│   ├── parking_logic.py
│   └── prediction_logic.py
│
├── frontend/
│   ├── public/
│   │   └── data/
│   │       └── sitabuldi_lane_inventory.geojson
│   └── src/
│       ├── App.jsx
│       ├── App.css
│       ├── index.css
│       └── main.jsx
│
├── Data/
│   ├── sitabuldi_lane_inventory.csv
│   ├── sitabuldi_lane_inventory.geojson
│   ├── sitabuldi_parking.geojson
│   └── sitabuldi_roads.geojson
│
├── .gitignore
└── README.md
```

## 🚀 Running the Project Locally

### Prerequisites

- Python
- Node.js and npm
- Git

### 1. Clone the repository

```bash
git clone https://github.com/harini-svg/Nagpur-ParkFinder.git
cd Nagpur-ParkFinder
```

### 2. Start the backend

Activate your Python virtual environment and install the backend dependencies.

```bash
cd backend
python -m uvicorn main:app --reload
```

The backend API will be available at:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Start the frontend

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the application at:

`http://localhost:5173`

The backend must be running for the frontend's API-connected features to work.

## 📊 Availability Indicators

| Colour | Meaning |
|---|---|
| 🟢 Green | Parking likely available |
| 🟠 Orange | Limited availability |
| 🔴 Red | Parking full or occupied |
| ⚪ Grey | Availability unknown |

Availability is based on recent reports. The system does not guarantee that a parking space will be available when a driver arrives.

## 🔐 Reporting and Verification

The application supports separate development test and live modes.

- **Test mode:** Used for development and demonstration without requiring GPS verification. Test reports are stored separately.
- **Live mode:** Requires location verification before accepting a parking report.

Development test reports must not be represented as genuine user reports.

## ⚠️ Current Limitations

- The initial mapped area focuses on Sitabuldi, Nagpur.
- Parking availability depends on voluntary user reports.
- Real-time sensor or IoT parking detection is not currently implemented.
- Legal parking permissions are not established solely through OpenStreetMap data.
- Predictions depend on the quantity and quality of available reports.
- The application requires deployment to become publicly accessible.

## 🔮 Future Enhancements

- Expand coverage to additional areas of Nagpur.
- Integrate verified municipal parking information.
- Improve availability prediction using more historical reports.
- Introduce more community reporting and verification mechanisms.
- Deploy the platform for public access.

## 👩‍💻 Project

**Nagpur ParkFinder**  
Developed for Junction 2027 – Advantage Vidarbha 2027.

**GitHub Repository:** https://github.com/harini-svg/Nagpur-ParkFinder

---

*Built to make urban parking discovery smarter and more accessible.*