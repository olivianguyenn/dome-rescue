import React from 'react';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
  ResponsiveContainer, Cell,
} from 'recharts';
import './AlgorithmComparison.css';

const ALGO_COLORS = ['#5c6b5c', '#40916c', '#1b4332'];
const SHORT_NAMES = {
  'Greedy Sequential': 'Greedy',
  'Hungarian Munkres': 'Hungarian',
  'Domain-Aware Heuristic': 'Domain-aware',
};

const AlgorithmComparison = ({ results }) => {
  if (!results?.results?.length) {
    return <div className="panel-empty">No results yet — run a scenario first.</div>;
  }

  const algResults = results.results;
  const best = algResults.reduce((a, b) => (a.total_score > b.total_score ? a : b));

  const chartData = algResults.map((r, i) => ({
    name: SHORT_NAMES[r.algorithm_name] || r.algorithm_name.split(' ')[0],
    score: Math.round(r.total_score * 10) / 10,
    coverage: Math.round(r.coverage_rate * 100),
    ms: Math.round(r.execution_time_ms * 100) / 100,
    fill: ALGO_COLORS[i] || '#57534e',
  }));

  return (
    <div className="results-page">
      <div className="results-hero">
        <div>
          <p className="results-eyebrow">Recommended for this scenario</p>
          <h2 className="results-winner">{SHORT_NAMES[best.algorithm_name] || best.algorithm_name}</h2>
          <p className="results-winner-meta">
            Score {Math.round(best.total_score * 10) / 10} · {Math.round(best.coverage_rate * 100)}% coverage ·{' '}
            {Math.round(best.average_response_time_minutes)} min avg response
          </p>
        </div>
        <div className="results-hero-stat">
          <span className="hero-stat-value">{best.num_assignments}</span>
          <span className="hero-stat-label">assignments</span>
        </div>
      </div>

      <div className="results-grid">
        {algResults.map((result, idx) => {
          const isBest = result.algorithm_name === best.algorithm_name;
          return (
            <article key={idx} className={`result-card ${isBest ? 'result-card-best' : ''}`}>
              {isBest && <span className="result-badge">Top score</span>}
              <h3>{SHORT_NAMES[result.algorithm_name] || result.algorithm_name}</h3>
              <dl className="result-metrics">
                <div>
                  <dt>Coverage</dt>
                  <dd>{Math.round(result.coverage_rate * 100)}%</dd>
                </div>
                <div>
                  <dt>Score</dt>
                  <dd>{Math.round(result.total_score * 10) / 10}</dd>
                </div>
                <div>
                  <dt>Response</dt>
                  <dd>{Math.round(result.average_response_time_minutes)}m</dd>
                </div>
                <div>
                  <dt>Runtime</dt>
                  <dd>{Math.round(result.execution_time_ms * 100) / 100}ms</dd>
                </div>
              </dl>
              <div className="coverage-bar">
                <div
                  className="coverage-fill"
                  style={{ width: `${result.coverage_rate * 100}%` }}
                />
              </div>
            </article>
          );
        })}
      </div>

      <section className="chart-panel">
        <h3>Score comparison</h3>
        <ResponsiveContainer width="100%" height={280}>
          <BarChart data={chartData} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" stroke="#e7e5e4" vertical={false} />
            <XAxis dataKey="name" tick={{ fill: '#78716c', fontSize: 13 }} axisLine={false} tickLine={false} />
            <YAxis tick={{ fill: '#78716c', fontSize: 12 }} axisLine={false} tickLine={false} />
            <Tooltip
              contentStyle={{
                borderRadius: 8,
                border: '1px solid #e7e5e4',
                fontSize: 13,
              }}
            />
            <Bar dataKey="score" name="Total score" radius={[6, 6, 0, 0]}>
              {chartData.map((entry, i) => (
                <Cell key={i} fill={entry.fill} />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </section>

      <section className="takeaway">
        <p>
          <strong>Greedy</strong> wins on speed for live dispatch.{' '}
          <strong>Hungarian</strong> optimizes the full batch when you can wait a few milliseconds.{' '}
          <strong>Domain-aware</strong> factors in granite elevation and helicopter reach — often the best fit for Half Dome SAR.
        </p>
      </section>
    </div>
  );
};

export default AlgorithmComparison;
