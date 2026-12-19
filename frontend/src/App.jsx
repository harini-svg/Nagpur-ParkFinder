import { useEffect, useState, useCallback } from "react";
import {
  MapContainer,
  TileLayer,
  GeoJSON,
  useMap,
} from "react-leaflet";
import L from "leaflet";
import {
  MapPin,
  Search,
  Clock,
  CarFront,
  LocateFixed,
  Navigation,
  Plus,
  Minus,
  Crosshair,
  Megaphone,
  HandHeart,
  Map as MapIcon,
  GitBranch,
  HeartHandshake,
  X,
  ParkingCircle,
  RefreshCw,
} from "lucide-react";

import "leaflet/dist/leaflet.css";
import "./App.css";

const API_URL = "https://nagpur-parkfinder-api.onrender.com";
const GEOJSON_URL = "/data/sitabuldi_lane_inventory.geojson";
const NAGPUR_CENTER = [21.1343, 79.0811];

const STATUS_COLORS = {
  green: "#16a34a",
  orange: "#f59e0b",
  red: "#dc2626",
  unknown: "#929f98",
};

function getLaneId(feature) {
  const properties = feature?.properties || {};

  return String(
    properties.lane_id ??
    properties.id ??
    properties.osm_id ??
    "Unknown lane"
  );
}

function MapControls() {
  const map = useMap();

  return (
    <div className="map-controls">
      <button onClick={() => map.zoomIn()} aria-label="Zoom in">
        <Plus />
      </button>

      <button onClick={() => map.zoomOut()} aria-label="Zoom out">
        <Minus />
      </button>

      <button
        onClick={() => map.setView(NAGPUR_CENTER, 16)}
        aria-label="Reset map view"
      >
        <Crosshair />
      </button>
    </div>
  );
}

function FocusSelectedLane({ laneData, selectedLane }) {
  const map = useMap();

  useEffect(() => {
    if (!laneData || !selectedLane) return;

    const feature = laneData.features?.find(
      (item) => getLaneId(item).toLowerCase() === selectedLane.toLowerCase()
    );

    if (!feature) return;

    const bounds = L.geoJSON(feature).getBounds();

    if (bounds.isValid()) {
      map.fitBounds(bounds, {
        padding: [80, 80],
        maxZoom: 19,
      });
    }
  }, [laneData, selectedLane, map]);

  return null;
}

function FitLaneBounds({ laneData }) {
  const map = useMap();

  useEffect(() => {
    if (!laneData) return;

    const bounds = L.geoJSON(laneData).getBounds();

    if (bounds.isValid()) {
      map.fitBounds(bounds, {
        padding: [35, 35],
        maxZoom: 16,
      });
    }
  }, [laneData, map]);

  return null;
}

function ParkingMap({
  selectedLane,
  onLaneSelect,
  availabilityByLane,
}) {
  const [laneData, setLaneData] = useState(null);
  const [mapError, setMapError] = useState("");

  useEffect(() => {
    let cancelled = false;

    fetch(GEOJSON_URL)
      .then((response) => {
        if (!response.ok) {
          throw new Error("Could not load Sitabuldi lane data.");
        }

        return response.json();
      })
      .then((data) => {
        if (!cancelled) {
          setLaneData(data);
          setMapError("");
        }
      })
      .catch((error) => {
        if (!cancelled) {
          setMapError(error.message);
          console.error(error);
        }
      });

    return () => {
      cancelled = true;
    };
  }, []);

  const getLaneStyle = useCallback(
    (feature) => {
      const laneId = getLaneId(feature);
      const result = availabilityByLane[laneId];
      const status = result?.status || "unknown";

      return {
        color: STATUS_COLORS[status] || STATUS_COLORS.unknown,
        weight: laneId === selectedLane ? 9 : 5,
        opacity: laneId === selectedLane ? 1 : 0.9,
        lineCap: "round",
        lineJoin: "round",
      };
    },
    [availabilityByLane, selectedLane]
  );

  const onEachLane = useCallback(
    (feature, layer) => {
      const laneId = getLaneId(feature);
      const status = availabilityByLane[laneId]?.status || "unknown";

      layer.bindTooltip(
        `Lane ID: ${laneId}<br/>Status: ${status.toUpperCase()}`,
        {
          sticky: true,
          direction: "top",
          className: "lane-tooltip",
        }
      );

      layer.on("click", () => {
        onLaneSelect(laneId);
        layer.openTooltip();
      });

      layer.on("mouseover", () => {
        layer.setStyle({
          weight: 9,
          opacity: 1,
        });
        layer.bringToFront();
      });

      layer.on("mouseout", () => {
        layer.setStyle(getLaneStyle(feature));
      });
    },
    [availabilityByLane, getLaneStyle, onLaneSelect]
  );

  return (
    <div className="map-shell">
      <MapContainer
        center={NAGPUR_CENTER}
        zoom={15}
        scrollWheelZoom={true}
        className="parking-map"
      >
        <TileLayer
          attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {laneData && (
          <>
            <FitLaneBounds laneData={laneData} />

            <FocusSelectedLane
              laneData={laneData}
              selectedLane={selectedLane}
            />

            <GeoJSON
              data={laneData}
              style={getLaneStyle}
              onEachFeature={onEachLane}
            />
          </>
        )}

        <MapControls />
      </MapContainer>

      {mapError && (
        <div className="map-error">{mapError}</div>
      )}

      <div className="map-legend">
        <strong>Parking Availability</strong>

        <div>
          <span className="legend-line available" />
          Available
        </div>

        <div>
          <span className="legend-line limited" />
          Limited
        </div>

        <div>
          <span className="legend-line full" />
          Full / Occupied
        </div>

        <div>
          <span className="legend-line unknown" />
          Unknown
        </div>
      </div>
    </div>
  );
}

function Header({ page, setPage }) {
  return (
    <header className="site-header">
      <div className="brand">
        <div className="brand-pin">
          <span>P</span>
        </div>

        <div>
          <div className="brand-name">Nagpur ParkFinder</div>
          <div className="brand-tagline">
            Find parking in Nagpur's side lanes
          </div>
        </div>
      </div>

      <nav className="main-nav">
        {["Home", "Report Parking", "About"].map((item) => {
          const key =
            item === "Home"
              ? "home"
              : item === "Report Parking"
                ? "report"
                : "about";

          return (
            <button
              key={key}
              className={`nav-link ${page === key ? "active" : ""}`}
              onClick={() => setPage(key)}
            >
              {item}
            </button>
          );
        })}
      </nav>
    </header>
  );
}

function HomePage({
  setPage,
  availabilityByLane,
  refreshAvailability,
  loadingAvailability,
  duration,
  setDuration,
  selectedLane,
  setSelectedLane,
  laneIds,
}) {
  const [location, setLocation] = useState("Sitabuldi, Nagpur");
  const [vehicle, setVehicle] = useState("four_wheeler");
  const [showPrompt, setShowPrompt] = useState(false);
  const [laneSearch, setLaneSearch] = useState("");
  const [searchMessage, setSearchMessage] = useState("");

  const selectedAvailability = availabilityByLane[selectedLane];

  const findLane = (event) => {
    event.preventDefault();

    const query = laneSearch.trim().toLowerCase();

    if (!query) {
      setSearchMessage("Please enter a lane ID.");
      return;
    }

    const exactMatch = laneIds.find(
      (id) => id.toLowerCase() === query
    );

    const partialMatches = laneIds.filter(
      (id) => id.toLowerCase().includes(query)
    );

    const match = exactMatch || (
      partialMatches.length === 1 ? partialMatches[0] : null
    );

    if (match) {
      setSelectedLane(match);
      setLaneSearch(match);
      setSearchMessage("Lane found and highlighted on the map.");
    } else if (partialMatches.length > 1) {
      setSearchMessage(
        `${partialMatches.length} lanes match. Enter a more specific ID.`
      );
    } else {
      setSearchMessage("No matching lane ID found.");
    }
  };

  const useLocation = () => {
    if (!navigator.geolocation) {
      alert("Location is not supported by this browser.");
      return;
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setLocation(
          `${position.coords.latitude.toFixed(5)}, ${position.coords.longitude.toFixed(5)}`
        );
      },
      () => {
        alert("Unable to access your location. Please allow location access.");
      }
    );
  };

  const getDirections = () => {
    if (!selectedLane) {
      alert("Please select a lane first.");
      return;
    }

    window.open(
      "https://www.openstreetmap.org/search?query=" +
      encodeURIComponent("Sitabuldi, Nagpur"),
      "_blank"
    );
  };

  return (
    <main className="page home-page">
      <section className="search-panel panel">
        <h1>Find Parking in Nagpur</h1>

        <p className="panel-subtitle">
          Check nearby side lanes for parking availability.
        </p>

        <label className="input-with-icon">
          <MapPin />

          <input
            value={location}
            onChange={(event) => setLocation(event.target.value)}
            placeholder="Enter location (e.g., Sitabuldi)"
          />

          <Search />
        </label>

        <button className="location-button" onClick={useLocation}>
          <LocateFixed />
          Use My Current Location
        </button>

        <form onSubmit={findLane} style={{ marginTop: "14px" }}>
          <label className="form-label">
            Search Lane ID
          </label>

          <label className="input-with-icon">
            <Search />

            <input
              list="parkfinder-lane-list"
              value={laneSearch}
              onChange={(event) => {
                setLaneSearch(event.target.value);
                setSearchMessage("");
              }}
              placeholder="Enter lane ID"
            />

            <datalist id="parkfinder-lane-list">
              {laneIds.map((id) => (
                <option key={id} value={id} />
              ))}
            </datalist>
          </label>

          <button
            type="submit"
            className="location-button"
            style={{ marginTop: "8px" }}
          >
            <Search />
            Find Lane
          </button>

          {searchMessage && (
            <p
              style={{
                fontSize: "13px",
                marginTop: "7px",
                color: searchMessage.includes("found")
                  ? "#15803d"
                  : "#b45309",
              }}
            >
              {searchMessage}
            </p>
          )}
        </form>

        <label className="select-field">
          <Clock />

          <select
            value={duration}
            onChange={(event) => setDuration(event.target.value)}
          >
            <option value="15">15 minutes</option>
            <option value="30">30 minutes</option>
            <option value="60">60 minutes</option>
            <option value="120">120 minutes</option>
          </select>
        </label>

        <label className="select-field">
          <CarFront />

          <select
            value={vehicle}
            onChange={(event) => setVehicle(event.target.value)}
          >
            <option value="two_wheeler">Two-wheeler</option>
            <option value="four_wheeler">Four-wheeler</option>
          </select>
        </label>

        <button
          className="primary-button"
          onClick={() => setShowPrompt(true)}
        >
          <Search />
          Find Parking
        </button>

        <button
          className="location-button"
          onClick={refreshAvailability}
          disabled={loadingAvailability}
        >
          <RefreshCw />
          {loadingAvailability ? "Refreshing..." : "Refresh Availability"}
        </button>
      </section>

      <section className="home-map-column">
        <ParkingMap
          selectedLane={selectedLane}
          onLaneSelect={setSelectedLane}
          availabilityByLane={availabilityByLane}
        />
      </section>

      <aside className="details-panel panel">
        <h2>{selectedLane || "Select a side lane"}</h2>

        <p className="muted">
          {selectedLane
            ? "Selected Sitabuldi side lane"
            : "Search for a lane ID or click a lane on the map"}
        </p>

        {selectedLane && (
          <div
            className={`availability-card ${
              selectedAvailability?.status || "unknown"
            }-card`}
          >
            <div className="availability-icon">
              <ParkingCircle />
            </div>

            <div>
              <strong>
                {selectedAvailability?.status === "green"
                  ? "Likely Available"
                  : selectedAvailability?.status === "orange"
                    ? "Limited Availability"
                    : selectedAvailability?.status === "red"
                      ? "Likely Occupied"
                      : "Availability Unknown"}
              </strong>

              <p>
                {selectedAvailability?.message ||
                  "No recent parking reports available."}
              </p>
            </div>
          </div>
        )}

        {selectedLane && (
          <>
            <div className="duration-info">
              <Clock />

              <div>
                <span>Recent reports</span>
                <strong>
                  {selectedAvailability?.recent_reports ?? 0}
                </strong>
              </div>
            </div>

            <div className="duration-info">
              <ParkingCircle />

              <div>
                <span>Confidence</span>
                <strong>
                  {selectedAvailability?.confidence || "None"}
                </strong>
              </div>
            </div>

            <div className="duration-info">
              <MapPin />

              <div>
                <span>Reported availability</span>
                <strong>
                  {selectedAvailability?.availability_percentage == null
                    ? "Unknown"
                    : `${selectedAvailability.availability_percentage}%`}
                </strong>
              </div>
            </div>
          </>
        )}

        <button
          className="primary-button"
          onClick={getDirections}
          disabled={!selectedLane}
        >
          <Navigation />
          Get Directions
        </button>
      </aside>

      {showPrompt && (
        <div className="prompt-overlay">
          <section className="report-prompt">
            <button
              className="prompt-close"
              onClick={() => setShowPrompt(false)}
              aria-label="Close"
            >
              <X />
            </button>

            <h2>
              <HeartHandshake />
              Help other drivers!
            </h2>

            <p>
              Have you found a parking spot? Share its availability to help
              others nearby.
            </p>

            <div className="prompt-actions">
              <button
                className="primary-button"
                onClick={() => {
                  setShowPrompt(false);
                  setPage("report");
                }}
              >
                Report Parking
              </button>

              <button
                className="secondary-button"
                onClick={() => setShowPrompt(false)}
              >
                Maybe Later
              </button>
            </div>

            <span className="prompt-note">
              Optional · You can skip this anytime.
            </span>
          </section>
        </div>
      )}
    </main>
  );
}

function ReportPage({
  availabilityByLane,
  duration,
  refreshAvailability,
  selectedLane,
  setSelectedLane,
  laneIds,
  onReportSubmitted,
}) {
  const [status, setStatus] = useState("available");
  const [vehicle, setVehicle] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [message, setMessage] = useState("");
  const [messageType, setMessageType] = useState("success");

  const getCurrentPosition = () =>
    new Promise((resolve, reject) => {
      if (!navigator.geolocation) {
        reject(new Error("Your browser does not support GPS location."));
        return;
      }

      navigator.geolocation.getCurrentPosition(
        resolve,
        (error) => {
          reject(
            new Error(
              error.code === 1
                ? "Location permission was denied."
                : "Unable to get your current location."
            )
          );
        },
        {
          enableHighAccuracy: true,
          timeout: 15000,
          maximumAge: 0,
        }
      );
    });

  const submitReport = async (event) => {
    event.preventDefault();
    setMessage("");

    if (!selectedLane) {
      setMessage("Please select a side lane first.");
      setMessageType("error");
      return;
    }

    setSubmitting(true);

    try {
      const healthResponse = await fetch(`${API_URL}/health`);

      if (!healthResponse.ok) {
        throw new Error("Could not connect to the backend.");
      }

      const health = await healthResponse.json();

      let latitude = null;
      let longitude = null;

      if (health.mode !== "test") {
        const position = await getCurrentPosition();
        latitude = position.coords.latitude;
        longitude = position.coords.longitude;
      }

      let sessionId = localStorage.getItem("parkfinder_session_id");

      if (!sessionId) {
        sessionId = window.crypto?.randomUUID
          ? window.crypto.randomUUID()
          : `session-${Date.now()}-${Math.random()}`;

        localStorage.setItem("parkfinder_session_id", sessionId);
      }

      const payload = {
        lane_id: selectedLane,
        status,
        vehicle_type: vehicle || null,
        duration_minutes: Number(duration),
        session_id: sessionId,
        reporter_lat: latitude,
        reporter_lon: longitude,
      };

      const response = await fetch(`${API_URL}/api/reports`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      });

      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        const detail = result.detail;

        throw new Error(
          typeof detail === "string"
            ? detail
            : detail?.message || "The report could not be submitted."
        );
      }

      await refreshAvailability();

      setMessage(
        result.message || "Your parking report was submitted successfully."
      );

      setMessageType("success");

      onReportSubmitted(selectedLane);

    } catch (error) {
      setMessage(error.message || "Report submission failed.");
      setMessageType("error");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <main className="page report-page">
      <section className="report-form-panel panel">
        <div className="report-heading">
          <div className="heading-icon">
            <Megaphone />
          </div>

          <div>
            <h1>Report Parking</h1>
            <p>
              Help others by sharing the current parking status of a side lane.
            </p>
          </div>
        </div>

        <form onSubmit={submitReport}>
          <label className="form-label">
            Select Lane <span>*</span>
          </label>

          <select
            className="form-select"
            value={selectedLane}
            onChange={(event) => setSelectedLane(event.target.value)}
            required
          >
            <option value="">Choose a side lane</option>

            {laneIds.map((laneId) => (
              <option key={laneId} value={laneId}>
                {laneId}
              </option>
            ))}
          </select>

          <label className="form-label">
            Parking Status <span>*</span>
          </label>

          <div className="status-options">
            {[
              ["available", "Available"],
              ["limited", "Limited"],
              ["full", "Full"],
            ].map(([value, label]) => (
              <button
                type="button"
                key={value}
                className={`status-option ${value} ${
                  status === value ? "selected" : ""
                }`}
                onClick={() => setStatus(value)}
              >
                <span className="status-radio" />
                {label}
              </button>
            ))}
          </div>

          <label className="form-label">
            Vehicle Type (Optional)
          </label>

          <select
            className="form-select"
            value={vehicle}
            onChange={(event) => setVehicle(event.target.value)}
          >
            <option value="">Not specified</option>
            <option value="four_wheeler">Car</option>
            <option value="two_wheeler">Two-wheeler</option>
          </select>

          <div className="form-label">
            Parking Duration: <strong>{duration} minutes</strong>
          </div>

          {message && (
            <p
              role="status"
              className={`report-feedback ${messageType}`}
              style={{ marginTop: "12px" }}
            >
              {message}
            </p>
          )}

          <button
            className="primary-button submit-button"
            type="submit"
            disabled={submitting}
          >
            <Navigation />
            {submitting ? "Submitting report..." : "Submit Report"}
          </button>
        </form>
      </section>

      <section className="report-map-column">
        <ParkingMap
          selectedLane={selectedLane}
          onLaneSelect={setSelectedLane}
          availabilityByLane={availabilityByLane}
        />
      </section>
    </main>
  );
}

function AboutPage({ setPage }) {
  return (
    <main className="page about-page">
      <section className="about-intro panel">
        <div className="about-title-row">
          <div className="about-logo">P</div>

          <div>
            <h1>About Nagpur ParkFinder</h1>
            <p>
              Simple side-lane parking discovery for Nagpur's busiest areas.
            </p>
          </div>
        </div>

        <p className="about-description">
          Nagpur ParkFinder helps drivers quickly identify which nearby side
          lanes in congested neighbourhoods like Sitabuldi, Dharampeth, Sadar,
          and Deekshabhoomi are likely to have parking availability—without
          complicated charts or guesswork.
        </p>
      </section>

      <section className="about-grid">
        <article className="about-card panel">
          <h2>
            <GitBranch />
            Why Side-Lane Discovery Matters
          </h2>

          <p>
            Main commercial roads fill up quickly and circling them adds to
            congestion. Nearby side lanes often have open spots just steps
            away from your destination.
          </p>
        </article>

        <article className="about-card panel">
          <h2>
            <MapIcon />
            Checking Availability
          </h2>

          <p>
            Enter an area or use your current GPS location, pick your parking
            duration and vehicle type, and view colour-coded side lanes on the
            map: green for likely available, orange for limited, red for
            occupied, and grey when unknown.
          </p>
        </article>

        <article className="about-card panel">
          <h2>
            <HandHeart />
            Optional Driver Reports
          </h2>

          <p>
            After parking, you can optionally share whether a side lane is
            Available, Limited, or Full. Reporting is always voluntary, and
            GPS proximity is checked only at submission to keep lane estimates
            trustworthy.
          </p>
        </article>

        <article className="about-card panel">
          <h2>
            <CarFront />
            Ready to Find a Spot?
          </h2>

          <p>
            Jump back to the map to check nearby side lanes in Nagpur or share
            a quick availability update.
          </p>

          <div className="about-actions">
            <button
              className="primary-button"
              onClick={() => setPage("home")}
            >
              Find Parking
            </button>

            <button
              className="secondary-button"
              onClick={() => setPage("report")}
            >
              Report Parking
            </button>
          </div>
        </article>
      </section>
    </main>
  );
}

export default function App() {
  const [page, setPage] = useState("home");
  const [duration, setDuration] = useState("30");
  const [selectedLane, setSelectedLane] = useState("");
  const [availabilityByLane, setAvailabilityByLane] = useState({});
  const [laneIds, setLaneIds] = useState([]);
  const [loadingAvailability, setLoadingAvailability] = useState(false);

  const refreshAvailability = useCallback(async () => {
    setLoadingAvailability(true);

    try {
      const response = await fetch(
        `${API_URL}/api/lanes/availability`,
        { cache: "no-store" }
      );

      if (!response.ok) {
        throw new Error("Could not fetch lane availability.");
      }

      const data = await response.json();
      const availabilityMap = {};
      const ids = [];

      for (const lane of data.lanes || []) {
        if (lane?.lane_id) {
          const id = String(lane.lane_id);
          ids.push(id);
          availabilityMap[id] = lane.availability ?? {
            status: "unknown",
            message: "No recent parking reports available.",
            recent_reports: 0,
            confidence: "none",
            availability_percentage: null,
          };
        }
      }

      setLaneIds([...new Set(ids)].sort());
      setAvailabilityByLane(availabilityMap);

      console.log(`Loaded lane IDs: ${ids.length}`);
    } catch (error) {
      console.error("Availability loading failed:", error);
    } finally {
      setLoadingAvailability(false);
    }
  }, []);

  useEffect(() => {
    refreshAvailability();

    const interval = setInterval(refreshAvailability, 30000);

    return () => clearInterval(interval);
  }, [refreshAvailability]);

  const handleReportSubmitted = (laneId) => {
    setSelectedLane(laneId);
    setPage("home");
  };

  return (
    <div className="app">
      <Header page={page} setPage={setPage} />

      {page === "home" && (
        <HomePage
          setPage={setPage}
          availabilityByLane={availabilityByLane}
          refreshAvailability={refreshAvailability}
          loadingAvailability={loadingAvailability}
          duration={duration}
          setDuration={setDuration}
          selectedLane={selectedLane}
          setSelectedLane={setSelectedLane}
          laneIds={laneIds}
        />
      )}

      {page === "report" && (
        <ReportPage
          availabilityByLane={availabilityByLane}
          duration={duration}
          refreshAvailability={refreshAvailability}
          selectedLane={selectedLane}
          setSelectedLane={setSelectedLane}
          laneIds={laneIds}
          onReportSubmitted={handleReportSubmitted}
        />
      )}

      {page === "about" && (
        <AboutPage setPage={setPage} />
      )}
    </div>
  );
}
