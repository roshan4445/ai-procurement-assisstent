import React, { useState } from 'react';

const formatINR = (val) => {
  if (val === undefined || val === null || val === "N/A") return "N/A";
  let num = typeof val === 'string' ? parseFloat(val.replace(/[^\d.-]/g, '')) : val;
  if (isNaN(num)) return val;
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency: 'INR',
    maximumFractionDigits: 0,
  }).format(num);
};

const ResultDisplay = ({ result, onUpdateOutcome, isUpdating }) => {
  const [outcomeData, setOutcomeData] = useState({
    final_price: '',
    outcome_notes: ''
  });

  if (!result) {
    return (
      <div className="card" style={{ flexGrow: 1 }}>
        <div className="empty-state">
          <svg className="empty-icon" style={{width: '64px', height: '64px', fill: 'none', stroke: 'currentColor', strokeWidth: '1.5', viewBox: '0 0 24 24'}} xmlns="http://www.w3.org/2000/svg">
            <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"></path>
          </svg>
          <h2 style={{ borderBottom: 'none', marginBottom: '0.5rem', color: 'var(--text-main)' }}>Awaiting Analysis</h2>
          <p style={{ maxWidth: '300px', fontSize: '0.875rem' }}>Submit negotiation details to generate a comprehensive AI strategy report.</p>
        </div>
      </div>
    );
  }

  const { 
    price_evaluation, counter_offer, strategy, insights, id,
    vendor_score, vendor_label, confidence, analytics, reasoning
  } = result;

  const handleChange = (e) => {
    const { name, value } = e.target;
    setOutcomeData(prev => ({
      ...prev,
      [name]: name === 'final_price' ? Number(value) : value
    }));
  };

  const handleUpdate = (e) => {
    e.preventDefault();
    if (!outcomeData.final_price || !outcomeData.outcome_notes) return;
    onUpdateOutcome({ id, ...outcomeData });
  };

  const renderBadge = (score, label) => {
    if (!score) return null;
    let badgeClass = 'badge success';
    let icon = '🟢';
    if (score < 6) { badgeClass = 'badge danger'; icon = '🔴'; }
    else if (score < 9) { badgeClass = 'badge warning'; icon = '🟡'; }
    
    return (
      <div className={badgeClass} style={{ fontSize: '0.875rem', padding: '0.375rem 0.875rem' }}>
        <span style={{ marginRight: '0.375rem' }}>{icon}</span> Score {score} — {label}
      </div>
    );
  };

  let confValue = confidence ? parseInt(confidence) : 0;
  let confText = 'Low';
  let confColor = 'var(--danger)';
  if (confValue > 80) {
    confText = 'High';
    confColor = 'var(--success)';
  } else if (confValue >= 50) {
    confText = 'Moderate';
    confColor = 'var(--warning)';
  }

  return (
    <div className="card">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem', flexWrap: 'wrap', gap: '1rem' }}>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <h2 style={{ margin: 0, padding: 0, borderBottom: 'none' }}>AI Strategy Report</h2>
          {vendor_score && renderBadge(vendor_score, vendor_label)}
        </div>
      </div>
      
      {confidence && (
        <div style={{ marginBottom: '2.5rem' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.875rem', marginBottom: '0.5rem' }}>
            <span style={{ fontWeight: 600, color: 'var(--text-main)' }}>AI Confidence</span>
            <span style={{ color: confColor, fontWeight: 700 }}>{confidence} ({confText})</span>
          </div>
          <div className="progress-container">
            <div className="progress-bar" style={{ width: confidence, backgroundColor: confColor }}></div>
          </div>
        </div>
      )}

      {analytics && analytics.negotiation_count > 0 && (
        <div className="analytics-grid">
          <div className="analytics-item">
            <div className="analytics-label">Historical Deals</div>
            <div className="analytics-val">{analytics.negotiation_count}</div>
          </div>
          <div className="analytics-item">
            <div className="analytics-label">Avg. Discount</div>
            <div className="analytics-val green">{analytics.avg_discount}</div>
          </div>
          <div className="analytics-item">
            <div className="analytics-label">Last Accepted</div>
            <div className="analytics-val">{formatINR(analytics.last_final_price)}</div>
          </div>
        </div>
      )}

      <div className="result-section highlight" style={{ textAlign: 'center', padding: '2rem', marginBottom: '2.5rem', background: '#f8fafc', border: '1px solid #cbd5e1' }}>
        <h3 style={{ color: 'var(--text-light)', fontSize: '1rem', marginBottom: '0.5rem' }}>Expected Target Offer</h3>
        <p style={{ margin: 0, fontWeight: '800', fontSize: '2.5rem', color: 'var(--primary)', letterSpacing: '-0.02em' }}>{formatINR(counter_offer)}</p>
        {(result.expected_range && result.expected_range !== "N/A") && (
          <div style={{ marginTop: '0.75rem', fontSize: '0.875rem', color: 'var(--text-main)', fontWeight: '500' }}>
            Data-Driven Range: <span style={{ color: 'var(--accent)', fontWeight: '600' }}>{result.expected_range}</span>
          </div>
        )}
      </div>

      {reasoning && (
        <div className="result-section reasoning-box" style={{ background: '#ffffff', border: '1px solid var(--card-border)', padding: '1.5rem', borderRadius: '8px', marginBottom: '2rem' }}>
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', fontSize: '1rem', color: '#0f172a', margin: '0 0 1rem 0' }}>
            💡 Why this price?
          </h3>
          <ul style={{ listStyleType: 'none', padding: 0, margin: '0 0 1.5rem 0', color: 'var(--text-main)', lineHeight: '1.8', fontSize: '0.875rem' }}>
            {analytics?.avg_discount && analytics?.avg_discount !== "N/A" && (
              <li>• <strong>Avg discount:</strong> {analytics.avg_discount}</li>
            )}
            {analytics?.last_final_price && analytics?.last_final_price !== "N/A" && (
              <li>• <strong>Last deal:</strong> {formatINR(analytics.last_final_price)}</li>
            )}
            <li>• <strong>AI Logic:</strong> {reasoning}</li>
          </ul>
          <div style={{ display: 'inline-block', padding: '0.75rem 1.25rem', background: '#f8fafc', border: '1px solid #e2e8f0', borderRadius: '6px', fontWeight: 600, color: '#0f172a', fontSize: '0.875rem' }}>
            👉 Suggested: {formatINR(counter_offer)}
          </div>
        </div>
      )}

      <div className="result-section">
        <h3>Price Evaluation</h3>
        <p style={{ fontSize: '0.875rem', color: 'var(--text-main)', lineHeight: '1.6' }}>{price_evaluation}</p>
      </div>

      <div className="result-section">
        <h3>Negotiation Playbook</h3>
        <ul className="strategy-list">
          {strategy && strategy.map((point, idx) => (
            <li key={idx}>{point}</li>
          ))}
        </ul>
      </div>

      <div className="result-section">
        <h3>Vendor Insights</h3>
        <ul className="insights-list">
          {insights && insights.map((point, idx) => (
            <li key={idx}>{point}</li>
          ))}
        </ul>
      </div>

      {id && (
        <div className="outcome-form">
          <h2 style={{ fontSize: '1.125rem' }}>Finalize Deal Record</h2>
          <form onSubmit={handleUpdate}>
            <div className="form-group">
              <label htmlFor="final_price">Final Settled Price (₹)</label>
              <input
                type="number"
                id="final_price"
                name="final_price"
                value={outcomeData.final_price}
                onChange={handleChange}
                required
                placeholder="e.g., 82000"
              />
            </div>
            <div className="form-group">
              <label htmlFor="outcome_notes">Outcome Notes</label>
              <textarea
                id="outcome_notes"
                name="outcome_notes"
                value={outcomeData.outcome_notes}
                onChange={handleChange}
                required
                placeholder="Provide feedback on the tactics used..."
              />
            </div>
            <button type="submit" className="btn-primary" disabled={isUpdating}>
              {isUpdating ? (
                <span style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
                  <span className="spinner"></span> 
                  Saving Record...
                </span>
              ) : 'Submit Deal Record'}
            </button>
          </form>
        </div>
      )}
    </div>
  );
};

export default ResultDisplay;
