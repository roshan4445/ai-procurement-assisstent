import React, { useState } from 'react';
import axios from 'axios';
import NegotiationForm from './components/NegotiationForm';
import ResultDisplay from './components/ResultDisplay';

function App() {
  const [result, setResult] = useState(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isUpdating, setIsUpdating] = useState(false);

  const handleNewNegotiation = async (formData) => {
    setIsGenerating(true);
    setResult(null); // Reset prev result
    try {
      const response = await axios.post('/api/new', formData);
      setResult(response.data);
    } catch (error) {
      console.error('Error creating negotiation:', error);
      alert('Failed to generate strategy. Please try again.');
    } finally {
      setIsGenerating(false);
    }
  };

  const handleUpdateOutcome = async (outcomeData) => {
    setIsUpdating(true);
    try {
      await axios.post('/api/update', outcomeData);
      alert('Outcome saved successfully and memory updated!');
    } catch (error) {
      console.error('Error updating outcome:', error);
      alert('Failed to save outcome. Please try again.');
    } finally {
      setIsUpdating(false);
    }
  };

  return (
    <div className="app-container">
      <header>
        <h1>AI Vendor Negotiation Co-Pilot</h1>
        <p className="subtitle">Your intelligent assistant for procurement negotiations</p>
      </header>
      
      <main className="main-content">
        <NegotiationForm onSubmit={handleNewNegotiation} isLoading={isGenerating} />
        <ResultDisplay 
          result={result} 
          onUpdateOutcome={handleUpdateOutcome} 
          isUpdating={isUpdating} 
        />
      </main>
    </div>
  );
}

export default App;
