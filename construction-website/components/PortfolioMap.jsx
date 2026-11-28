"use client";

import { MapContainer, TileLayer, Marker, Popup } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import L from "leaflet";

// Self-contained SVG map pin (never breaks or relies on external image URLs)
const icon = L.divIcon({
  className: "custom-pin",
  html: `<svg xmlns="http://w3.org" viewBox="0 0 24 24" fill="#dc2626" stroke="#ffffff" stroke-width="1.5" width="36" height="36">
    <path d="M12 2C8.13 2 5 5.13 5 9c0 5.25 7 13 7 13s7-7.75 7-13c0-3.87-3.13-7-7-7zm0 9.5a2.5 2.5 0 1 1 0-5 2.5 2.5 0 0 1 0 5z"/>
  </svg>`,
  iconSize: L.point(36, 36),
  iconAnchor: L.point(18, 36),
  popupAnchor: L.point(0, -36),
});


// Add your construction project locations here
const projects = [
  {
    id: 4,
    name: "Museum Building – Rajbanshi Sanskritik Bikas Pratisthan",
    location: "Bhadrapur Municipality-6, Jhapa",
    coords: [26.5448, 88.0765]  ,
    description:
      "Construction of a museum building at Rajbanshi Sanskritik Bikas Pratisthan.",
    status: "Ongoing",
  },
  {
    id: 5,
    name: "Ganeshman Singh Study Institute",
    location: "Shivasatakshi-11, Jhiljhile, Jhapa",
    coords: [26.64429, 87.81017]  ,
    description:
      "Construction of necessary infrastructure for the Technical and Vocational School.",
    status: "Ongoing",
  },
  {
    id: 6,
    name: "Polytechnic Institute Building",
    location: "Kachankawal Rural Municipality-6, Jhapa",
    coords: [26.4316, 88.0327]  ,
    description:
      "Construction of the Polytechnic Institute building in Kachankawal.",
    status: "Ongoing",
  },
  {
    id: 7,
    name: "Area Police Office, Nijgadh",
    location: "Nijgadh, Bara",
    coords: [27.17872, 85.18643]  ,
    description:
      "Construction of office, barrack, mess, toilet and associated facilities.",
    status: "Ongoing",
  },
];

export default function PortfolioMap() {
  // Geographic center of Nepal
  const nepalCenter = [26.85, 86.60];

  return (
    <div className="h-[450px] w-full rounded-xl overflow-hidden shadow-lg border border-gray-200">
      <MapContainer
        center={nepalCenter}
        zoom={7}
        scrollWheelZoom={false}
        className="h-full w-full"
      >
        <TileLayer
          attribution='&copy; <a href="https://openstreetmap.org">OpenStreetMap</a>'
          url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
        />

        {projects.map((project) => (
          <Marker key={project.id} position={project.coords} icon={icon}>
            <Popup>
              <div className="p-1">
                <h3 className="font-bold text-sm text-gray-900">
                  {project.name}
                </h3>
                <p className="text-xs font-medium text-blue-600 mb-1">
                  📍 {project.location}
                </p>
                <p className="text-xs text-gray-600">{project.description}</p>
              </div>
            </Popup>
          </Marker>
        ))}
      </MapContainer>
    </div>
  );
}
