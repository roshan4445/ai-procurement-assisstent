import React, { useState } from 'react';

const NegotiationForm = ({ onSubmit, isLoading }) => {
  const [formData, setFormData] = useState({
    vendor: '',
    quoted_price: '',
    context: '',
    notes: ''
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: name === 'quoted_price' ? Number(value) : value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmit(formData);
  };

  return (
    <div className="card">
      <h2>Negotiation Details</h2>
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label htmlFor="vendor">Vendor Entity</label>
          <input
            type="text"
            id="vendor"
            name="vendor"
            value={formData.vendor}
            onChange={handleChange}
            required
            placeholder="e.g., Salesforce, Oracle..."
          />
        </div>
        
        <div className="form-group">
          <label htmlFor="quoted_price">Quoted Price (₹)</label>
          <input
            type="number"
            id="quoted_price"
            name="quoted_price"
            value={formData.quoted_price}
            onChange={handleChange}
            required
            placeholder="e.g., 100000"
          />
        </div>

        <div className="form-group">
          <label htmlFor="context">Procurement Context</label>
          <input
            type="text"
            id="context"
            name="context"
            value={formData.context}
            onChange={handleChange}
            required
            placeholder="e.g., Enterprise license renewal"
          />
        </div>

        <div className="form-group">
          <label htmlFor="notes">Additional Variables</label>
          <textarea
            id="notes"
            name="notes"
            value={formData.notes}
            onChange={handleChange}
            required
            placeholder="Provide prior discounts, urgent needs, alternative vendors..."
          />
        </div>

        <button type="submit" className="btn-primary" disabled={isLoading}>
          {isLoading ? (
            <span style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.5rem' }}>
              <span className="spinner"></span> Processing Data...
            </span>
          ) : '⚡ Analyze Negotiation'}
        </button>
      </form>
    </div>
  );
};

export default NegotiationForm;
