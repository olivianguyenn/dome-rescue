import React, { useState } from 'react';
import axios from 'axios';
import MapVisualization from './components/MapVisualization';
import AlgorithmComparison from './components/AlgorithmComparison';
import DispatchInterface from './components/DispatchInterface';
import './App.css';

const NAV = [
  { id: 'dispatch', label: 'Scenario', icon: '◈' },
  { id: 'comparison', label: 'Results', icon: '◎', needsResults: true },
  { id: 'map', label: 'Map', icon: '◇', needsResults: true },
];

function App() {
  const [activeTab, setActiveTab] = useState('dispatch');
  const [allocationResults, setAllocationResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [resources, setResources] = useState([]);
  const [emergencies, setEmergencies] = useState([]);
  const [toast, setToast] = useState(null);
  const API_BASE = 'http://localhost:8000/api';

  const showToast = (message, type = 'error') => {
    setToast({ message, type });
    setTimeout(() => setToast(null), 5000);
  };

  const handleAllocate = async (resourcesData, emergenciesData) => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_BASE}/allocation/allocate`, {
        resources_data: resourcesData,
        emergencies_data: emergenciesData,
      });
      setAllocationResults(response.data);
      setResources(response.data.resources || resourcesData);
      setEmergencies(response.data.emergencies || emergenciesData);
      setActiveTab('comparison');
    } catch (error) {
      console.error('Allocation error:', error);
      showToast(error.response?.data?.detail || error.message || 'Allocation failed');
    } finally {
      setLoading(false);
    }
  };

  const bestResult = allocationResults?.results?.reduce(
    (best, curr) => (curr.total_score > best.total_score ? curr : best),
    allocationResults?.results?.[0]
  );

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div className="brand">
          <span className="brand-mark" aria-hidden>▲</span>
          <div>
            <span className="brand-name">Dome Rescue</span>
            <span className="brand-tag">Yosemite SAR</span>
          </div>
        </div>

        <nav className="sidebar-nav">
          {NAV.map((item) => {
            const disabled = item.needsResults && !allocationResults;
            return (
              <button
                key={item.id}
                type="button"
                className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
                onClick={() => !disabled && setActiveTab(item.id)}
                disabled={disabled}
                title={disabled ? 'Run a scenario first' : item.label}
              >
                <span className="nav-icon">{item.icon}</span>
                {item.label}
              </button>
            );
          })}
        </nav>

        {allocationResults && (
          <div className="sidebar-status">
            <p className="status-label">Last run</p>
            <p className="status-value">{resources.length} units · {emergencies.length} calls</p>
            {bestResult && (
              <p className="status-hint">
                Best: {bestResult.algorithm_name.split(' ')[0]} · {Math.round(bestResult.coverage_rate * 100)}% covered
              </p>
            )}
          </div>
        )}
      </aside>

      <div className="main">
        <header className="topbar">
          <div>
            <h1 className="page-title">
              {activeTab === 'dispatch' && 'Configure scenario'}
              {activeTab === 'comparison' && 'Algorithm results'}
              {activeTab === 'map' && 'Operational map'}
            </h1>
            <p className="page-subtitle">
              {activeTab === 'dispatch' && 'Half Dome search & rescue resource allocation'}
              {activeTab === 'comparison' && 'Compare greedy, Hungarian, and terrain-aware dispatch'}
              {activeTab === 'map' && 'Live assignments over OpenStreetMap'}
            </p>
          </div>
          {allocationResults && (
            <div className="topbar-chips">
              <span className="chip">{resources.length} resources</span>
              <span className="chip chip-alert">{emergencies.length} emergencies</span>
            </div>
          )}
        </header>

        <main className="main-content">
          {activeTab === 'dispatch' && (
            <DispatchInterface onAllocate={handleAllocate} loading={loading} />
          )}
          {activeTab === 'map' && allocationResults && (
            <MapVisualization
              resources={resources}
              emergencies={emergencies}
              allocationResults={allocationResults}
            />
          )}
          {activeTab === 'comparison' && allocationResults && (
            <AlgorithmComparison results={allocationResults} />
          )}
        </main>
      </div>

      {toast && (
        <div className={`toast toast-${toast.type}`} role="alert">
          {toast.message}
        </div>
      )}
    </div>
  );
}

export default App;
