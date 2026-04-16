import React, { useEffect } from 'react';
import { useDispatch } from 'react-redux';
import { fetchHCPs } from '../redux/slices/hcpSlice';
import { fetchMaterials } from '../redux/slices/materialSlice';
import { fetchSamples } from '../redux/slices/sampleSlice';
import InteractionForm from '../components/InteractionForm';
import AIChatPanel from '../components/AIChatPanel';
import './LogInteractionScreen.css';

const LogInteractionScreen = () => {
  const dispatch = useDispatch();

  useEffect(() => {
    dispatch(fetchHCPs());
    dispatch(fetchMaterials());
    dispatch(fetchSamples());
  }, [dispatch]);

  return (
    <div className="log-interaction-container animate-fade-in">
      <div className="title-section">
        <h1 className="screen-title">Log HCP Interaction</h1>
        <p className="screen-subtitle">Record your engagement details manually or use the AI Assistant</p>
      </div>
      
      <div className="panels-container">
        <div className="form-panel-wrapper">
          <InteractionForm />
        </div>
        <div className="chat-panel-wrapper">
          <AIChatPanel />
        </div>
      </div>
    </div>
  );
};

export default LogInteractionScreen;
