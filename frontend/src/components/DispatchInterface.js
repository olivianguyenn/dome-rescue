import React, { useState } from 'react';
import './DispatchInterface.css';

const HALF_DOME_LAT = 37.7265;
const HALF_DOME_LON = -119.5316;
const HALF_DOME_ELEVATION = 2634;

const now = () => new Date().toISOString();
const availEnd = () => new Date(Date.now() + 12 * 60 * 60 * 1000).toISOString();

const ALL_RESOURCES = [
  { name: 'Sierra Rescue One', resource_type: 'helicopter', latitude: 37.8716, longitude: -119.3700, elevation: 2600, equipment: ['medical', 'thermal', 'communication'], speed_kmh: 280, capacity: 4, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Sierra Rescue Two', resource_type: 'helicopter', latitude: 37.7413, longitude: -119.5864, elevation: 1200, equipment: ['medical', 'rappel', 'communication'], speed_kmh: 280, capacity: 4, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Half Dome Base Camp Team', resource_type: 'ground_team', latitude: 37.7247, longitude: -119.5336, elevation: 2100, equipment: ['search', 'rappel', 'communication'], speed_kmh: 8, capacity: 6, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Search Drone Alpha', resource_type: 'drone', latitude: 37.7450, longitude: -119.5500, elevation: 1500, equipment: ['thermal', 'search', 'communication'], speed_kmh: 80, capacity: 1, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Yosemite Valley SAR Team', resource_type: 'ground_team', latitude: 37.7484, longitude: -119.5886, elevation: 1200, equipment: ['medical', 'search', 'communication'], speed_kmh: 10, capacity: 8, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Glacier Point Drone Beta', resource_type: 'drone', latitude: 37.7281, longitude: -119.5735, elevation: 2200, equipment: ['thermal', 'search'], speed_kmh: 75, capacity: 1, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Tuolumne Quick Response', resource_type: 'ground_team', latitude: 37.8733, longitude: -119.3564, elevation: 2600, equipment: ['medical', 'rappel', 'search'], speed_kmh: 7, capacity: 5, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'El Capitan Rope Team', resource_type: 'ground_team', latitude: 37.7341, longitude: -119.6370, elevation: 900, equipment: ['rappel', 'search', 'communication'], speed_kmh: 6, capacity: 4, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Mariposa Grove Air Unit', resource_type: 'helicopter', latitude: 37.7508, longitude: -119.5839, elevation: 1400, equipment: ['medical', 'communication'], speed_kmh: 260, capacity: 3, availability_start: now(), availability_end: availEnd(), is_available: true },
  { name: 'Thermal Drone Charlie', resource_type: 'drone', latitude: 37.7150, longitude: -119.5200, elevation: 1800, equipment: ['thermal', 'communication'], speed_kmh: 85, capacity: 1, availability_start: now(), availability_end: availEnd(), is_available: true },
];

const ALL_EMERGENCIES = [
  { location: { latitude: HALF_DOME_LAT, longitude: HALF_DOME_LON, elevation: HALF_DOME_ELEVATION }, severity: 'critical', report_time: now(), required_equipment: ['medical', 'rappel'], hikers_count: 2, description: 'Injured climber at Half Dome summit with broken leg', max_response_time_minutes: 60 },
  { location: { latitude: HALF_DOME_LAT + 0.004, longitude: HALF_DOME_LON - 0.003, elevation: 2400 }, severity: 'high', report_time: now(), required_equipment: ['search', 'communication'], hikers_count: 3, description: 'Lost group of 3 hikers on Half Dome trail', max_response_time_minutes: 90 },
  { location: { latitude: HALF_DOME_LAT - 0.003, longitude: HALF_DOME_LON + 0.005, elevation: 2300 }, severity: 'medium', report_time: now(), required_equipment: ['medical'], hikers_count: 1, description: 'Hiker with severe dehydration on sub-dome', max_response_time_minutes: 120 },
  { location: { latitude: HALF_DOME_LAT + 0.002, longitude: HALF_DOME_LON + 0.002, elevation: 2500 }, severity: 'low', report_time: now(), required_equipment: ['medical'], hikers_count: 1, description: 'Sprained ankle on cables section', max_response_time_minutes: 180 },
  { location: { latitude: HALF_DOME_LAT - 0.005, longitude: HALF_DOME_LON - 0.004, elevation: 2100 }, severity: 'critical', report_time: now(), required_equipment: ['medical', 'search'], hikers_count: 2, description: 'Rockfall injury near Nevada Fall junction', max_response_time_minutes: 45 },
  { location: { latitude: HALF_DOME_LAT + 0.006, longitude: HALF_DOME_LON + 0.001, elevation: 2550 }, severity: 'high', report_time: now(), required_equipment: ['rappel', 'medical'], hikers_count: 1, description: 'Stranded climber on cables during storm', max_response_time_minutes: 75 },
  { location: { latitude: HALF_DOME_LAT - 0.002, longitude: HALF_DOME_LON - 0.006, elevation: 2000 }, severity: 'medium', report_time: now(), required_equipment: ['search', 'communication'], hikers_count: 4, description: 'Separated family on Mist Trail approach', max_response_time_minutes: 100 },
  { location: { latitude: HALF_DOME_LAT + 0.001, longitude: HALF_DOME_LON - 0.007, elevation: 2350 }, severity: 'high', report_time: now(), required_equipment: ['medical', 'thermal'], hikers_count: 1, description: 'Hypothermia on exposed ridge below summit', max_response_time_minutes: 80 },
  { location: { latitude: HALF_DOME_LAT - 0.007, longitude: HALF_DOME_LON + 0.003, elevation: 1900 }, severity: 'low', report_time: now(), required_equipment: ['communication'], hikers_count: 2, description: 'Disoriented hikers below tree line', max_response_time_minutes: 150 },
  { location: { latitude: HALF_DOME_LAT + 0.003, longitude: HALF_DOME_LON - 0.002, elevation: 2620 }, severity: 'critical', report_time: now(), required_equipment: ['medical', 'communication'], hikers_count: 1, description: 'Cardiac event at summit plateau', max_response_time_minutes: 30 },
];

const PRESETS = [
  { id: 'light', label: 'Light', resources: 3, emergencies: 2 },
  { id: 'standard', label: 'Standard', resources: 4, emergencies: 3 },
  { id: 'busy', label: 'Busy day', resources: 7, emergencies: 6 },
  { id: 'max', label: 'Full scale', resources: 10, emergencies: 10 },
];

const TYPE_LABELS = { helicopter: 'Air', ground_team: 'Ground', drone: 'Drone' };

const DispatchInterface = ({ onAllocate, loading }) => {
  const [numResources, setNumResources] = useState(4);
  const [numEmergencies, setNumEmergencies] = useState(3);

  const previewResources = ALL_RESOURCES.slice(0, numResources);
  const previewEmergencies = ALL_EMERGENCIES.slice(0, numEmergencies);

  const runScenario = () => {
    onAllocate(previewResources, previewEmergencies);
  };

  const applyPreset = (preset) => {
    setNumResources(preset.resources);
    setNumEmergencies(preset.emergencies);
  };

  const countByType = (items, key) =>
    items.reduce((acc, item) => {
      const t = item[key];
      acc[t] = (acc[t] || 0) + 1;
      return acc;
    }, {});

  const resourceCounts = countByType(previewResources, 'resource_type');
  const severityCounts = countByType(previewEmergencies, 'severity');

  return (
    <div className="dispatch">
      <div className="dispatch-grid">
        <section className="card card-primary">
          <div className="card-head">
            <h2>Scenario builder</h2>
            <p>Pick a preset or dial in units and incidents for the Half Dome sector.</p>
          </div>

          <div className="presets">
            {PRESETS.map((p) => (
              <button
                key={p.id}
                type="button"
                className={`preset-btn ${
                  numResources === p.resources && numEmergencies === p.emergencies ? 'active' : ''
                }`}
                onClick={() => applyPreset(p)}
              >
                <span className="preset-label">{p.label}</span>
                <span className="preset-meta">{p.resources} resources · {p.emergencies} emergencies</span>
              </button>
            ))}
          </div>

          <div className="sliders">
            <div className="slider-block">
              <div className="slider-header">
                <label htmlFor="numResources">Resources deployed</label>
                <span className="slider-value">{numResources}</span>
              </div>
              <input
                id="numResources"
                type="range"
                min={1}
                max={10}
                value={numResources}
                onChange={(e) => setNumResources(Number(e.target.value))}
              />
            </div>
            <div className="slider-block">
              <div className="slider-header">
                <label htmlFor="numEmergencies">Active emergencies</label>
                <span className="slider-value">{numEmergencies}</span>
              </div>
              <input
                id="numEmergencies"
                type="range"
                min={1}
                max={10}
                value={numEmergencies}
                onChange={(e) => setNumEmergencies(Number(e.target.value))}
              />
            </div>
          </div>

          <button
            type="button"
            className="btn-run"
            onClick={runScenario}
            disabled={loading}
          >
            {loading ? (
              <>
                <span className="spinner" aria-hidden />
                Running allocation…
              </>
            ) : (
              'Run all three algorithms'
            )}
          </button>
        </section>

        <section className="card">
          <h3 className="card-title-sm">Scenario preview</h3>
          <div className="preview-stats">
            <div className="preview-stat">
              <span className="preview-num">{numResources}</span>
              <span className="preview-label">Resources</span>
              <div className="preview-tags">
                {Object.entries(resourceCounts).map(([type, n]) => (
                  <span key={type} className={`tag tag-${type}`}>
                    {n} {TYPE_LABELS[type]}
                  </span>
                ))}
              </div>
            </div>
            <div className="preview-stat">
              <span className="preview-num">{numEmergencies}</span>
              <span className="preview-label">Emergencies</span>
              <div className="preview-tags">
                {Object.entries(severityCounts).map(([sev, n]) => (
                  <span key={sev} className={`tag tag-sev-${sev}`}>{n} {sev}</span>
                ))}
              </div>
            </div>
          </div>

          <ul className="preview-list">
            {previewEmergencies.slice(0, 4).map((e, i) => (
              <li key={i}>
                <span className={`dot dot-${e.severity}`} />
                {e.description}
              </li>
            ))}
            {numEmergencies > 4 && (
              <li className="preview-more">+{numEmergencies - 4} more incidents</li>
            )}
          </ul>
        </section>
      </div>

      <section className="algorithms-strip">
        <article className="algo-card">
          <h4>Greedy</h4>
          <p>Priority-ordered, one assignment at a time. Fast enough for live dispatch.</p>
        </article>
        <article className="algo-card">
          <h4>Hungarian</h4>
          <p>Batch-optimal pairing via the assignment problem. Best global match per run.</p>
        </article>
        <article className="algo-card algo-card-featured">
          <h4>Domain-aware</h4>
          <p>Weights elevation, equipment fit, and air access for Half Dome terrain.</p>
        </article>
      </section>
    </div>
  );
};

export default DispatchInterface;
