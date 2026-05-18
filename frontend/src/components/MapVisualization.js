import React, { useMemo, useState } from 'react';
import { MapContainer, TileLayer, CircleMarker, Popup, Polyline, useMap } from 'react-leaflet';
import 'leaflet/dist/leaflet.css';
import './MapVisualization.css';

const HALF_DOME_CENTER = [37.7265, -119.5316];

const RESOURCE_COLORS = {
  helicopter: '#dc2626',
  ground_team: '#1d4ed8',
  drone: '#15803d',
};

const SEVERITY_COLORS = {
  critical: '#b91c1c',
  high: '#c2410c',
  medium: '#b45309',
  low: '#4d7c0f',
};

const ALGO_SHORT = {
  'Greedy Sequential': 'Greedy',
  'Hungarian Munkres': 'Hungarian',
  'Domain-Aware Heuristic': 'Domain-aware',
};

function FitBounds({ positions }) {
  const map = useMap();
  React.useEffect(() => {
    if (positions.length > 0) {
      map.fitBounds(positions, { padding: [40, 40], maxZoom: 13 });
    }
  }, [map, positions]);
  return null;
}

const MapVisualization = ({ resources, emergencies, allocationResults }) => {
  const [selectedAlgorithm, setSelectedAlgorithm] = useState(0);

  const result = allocationResults?.results?.[selectedAlgorithm];
  const assignments = useMemo(() => result?.assignments || [], [result]);

  const resourceById = useMemo(
    () => Object.fromEntries(resources.map((r) => [r.id, r])),
    [resources]
  );

  const emergencyById = useMemo(
    () => Object.fromEntries(emergencies.map((e) => [e.id, e])),
    [emergencies]
  );

  const allPositions = useMemo(() => {
    const pts = [];
    resources.forEach((r) => pts.push([r.latitude, r.longitude]));
    emergencies.forEach((e) => pts.push([e.location.latitude, e.location.longitude]));
    return pts;
  }, [resources, emergencies]);

  const assignmentLines = useMemo(() => {
    return assignments
      .flatMap((assignment) => {
        const emergency = emergencyById[assignment.emergency_id];
        if (!emergency) return [];
        const emgPos = [emergency.location.latitude, emergency.location.longitude];
        return assignment.resource_ids
          .map((resourceId) => {
            const resource = resourceById[resourceId];
            if (!resource) return null;
            return {
              key: `${assignment.emergency_id}-${resourceId}`,
              positions: [[resource.latitude, resource.longitude], emgPos],
            };
          })
          .filter(Boolean);
      });
  }, [assignments, emergencyById, resourceById]);

  if (!allocationResults?.results) {
    return <div className="panel-empty">No results to display</div>;
  }

  if (!emergencies.length || !resources.length) {
    return <div className="panel-empty">No resources or emergencies to display</div>;
  }

  return (
    <div className="map-page">
      <div className="map-layout">
        <div className="map-main">
          <div className="map-toolbar">
            <select
              id="algo-select"
              className="map-select"
              value={selectedAlgorithm}
              onChange={(e) => setSelectedAlgorithm(parseInt(e.target.value, 10))}
              aria-label="Algorithm"
            >
              {allocationResults.results.map((r, idx) => (
                <option key={idx} value={idx}>
                  {ALGO_SHORT[r.algorithm_name] || r.algorithm_name}
                </option>
              ))}
            </select>
            <div className="map-toolbar-stats">
              <span>{assignments.length} assigned</span>
              <span>{Math.round(result.coverage_rate * 100)}% coverage</span>
            </div>
          </div>

          <MapContainer center={HALF_DOME_CENTER} zoom={12} className="leaflet-map" scrollWheelZoom>
            <TileLayer
              attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OSM</a>'
              url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
            />
            <FitBounds positions={allPositions} />

            {assignmentLines.map((line) => (
              <Polyline
                key={line.key}
                positions={line.positions}
                pathOptions={{ color: '#2d6a4f', weight: 3, dashArray: '6 8', opacity: 0.9 }}
              />
            ))}

            {resources.map((resource) => (
              <CircleMarker
                key={resource.id || resource.name}
                center={[resource.latitude, resource.longitude]}
                radius={9}
                pathOptions={{
                  color: '#fff',
                  weight: 2,
                  fillColor: RESOURCE_COLORS[resource.resource_type] || '#57534e',
                  fillOpacity: 1,
                }}
              >
                <Popup>
                  <strong>{resource.name}</strong>
                  <br />
                  <span className="popup-type">{resource.resource_type.replace('_', ' ')}</span>
                </Popup>
              </CircleMarker>
            ))}

            {emergencies.map((emergency) => (
              <CircleMarker
                key={emergency.id || emergency.description}
                center={[emergency.location.latitude, emergency.location.longitude]}
                radius={11}
                pathOptions={{
                  color: SEVERITY_COLORS[emergency.severity] || '#57534e',
                  weight: 3,
                  fillColor: SEVERITY_COLORS[emergency.severity] || '#57534e',
                  fillOpacity: 0.25,
                }}
              >
                <Popup>
                  <strong className={`popup-sev popup-sev-${emergency.severity}`}>
                    {emergency.severity}
                  </strong>
                  <br />
                  {emergency.description}
                </Popup>
              </CircleMarker>
            ))}
          </MapContainer>

          <div className="map-legend-inline">
            <span><i className="leg-dot leg-heli" /> Air</span>
            <span><i className="leg-dot leg-ground" /> Ground</span>
            <span><i className="leg-dot leg-drone" /> Drone</span>
            <span><i className="leg-line" /> Route</span>
          </div>
        </div>

        <aside className="map-sidebar">
          <div className="map-stat-row">
            <div className="map-stat">
              <span className="map-stat-n">{assignments.length}</span>
              <span className="map-stat-l">Assignments</span>
            </div>
            <div className="map-stat">
              <span className="map-stat-n">{Math.round(result.average_response_time_minutes)}</span>
              <span className="map-stat-l">Avg min</span>
            </div>
            <div className="map-stat">
              <span className="map-stat-n">{Math.round(result.total_score * 10) / 10}</span>
              <span className="map-stat-l">Score</span>
            </div>
          </div>

          <h3 className="sidebar-title">Dispatches</h3>
          <div className="dispatch-list">
            {assignments.length === 0 ? (
              <p className="dispatch-empty">No assignments for this algorithm.</p>
            ) : (
              assignments.map((assignment, idx) => {
                const emergency = emergencyById[assignment.emergency_id];
                const names = assignment.resource_ids
                  .map((rid) => resourceById[rid]?.name)
                  .filter(Boolean)
                  .join(', ');
                return (
                  <article key={idx} className="dispatch-card">
                    <span className={`dispatch-sev dispatch-sev-${emergency?.severity}`}>
                      {emergency?.severity}
                    </span>
                    <p className="dispatch-desc">{emergency?.description}</p>
                    <p className="dispatch-unit">→ {names || '—'}</p>
                  </article>
                );
              })
            )}
          </div>
        </aside>
      </div>
    </div>
  );
};

export default MapVisualization;
