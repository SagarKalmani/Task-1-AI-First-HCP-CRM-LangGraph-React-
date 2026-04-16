import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { updateForm, createInteraction } from '../redux/slices/interactionSlice';
import { Mic, Search, Plus, Save, CheckCircle2, ChevronDown, Calendar, Clock, Smile, Meh, Frown, Sparkles } from 'lucide-react';
import './InteractionForm.css';

const InteractionForm = () => {
  const dispatch = useDispatch();
  const form = useSelector(state => state.interactions.form);
  const loading = useSelector(state => state.interactions.loading);
  
  const hcps = useSelector(state => state.hcps.list);
  const [showHcpDropdown, setShowHcpDropdown] = useState(false);
  const [hcpSearch, setHcpSearch] = useState('');

  const handleChange = (e) => {
    const { name, value } = e.target;
    dispatch(updateForm({ [name]: value }));
  };

  const handleSelectHcp = (hcp) => {
    dispatch(updateForm({ hcpId: hcp.id, hcpName: hcp.name }));
    setHcpSearch(hcp.name);
    setShowHcpDropdown(false);
  };

  const filteredHcps = hcps.filter(h => 
    h.name.toLowerCase().includes(hcpSearch.toLowerCase()) || 
    (h.specialty && h.specialty.toLowerCase().includes(hcpSearch.toLowerCase()))
  );

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!form.hcpId) {
      alert("Please select an HCP");
      return;
    }
    
    // Construct payload
    const payload = {
      hcp_id: form.hcpId,
      interaction_type: form.interactionType,
      interaction_date: form.date,
      interaction_time: form.time || null,
      topics_discussed: form.topicsDiscussed,
      sentiment: form.sentiment,
      outcomes: form.outcomes,
      follow_up_actions: form.followUpActions,
    };
    
    dispatch(createInteraction(payload));
    alert("Interaction logged successfully");
  };

  return (
    <div className="interaction-form-container">
      <div className="form-header">
        <h3>Interaction Details</h3>
      </div>
      
      <form className="form-body" onSubmit={handleSubmit}>
        {/* ROW 1: HCP and Type */}
        <div className="form-row">
          <div className="form-group hcp-select-group">
            <label>HCP Name</label>
            <div className="search-select-wrapper">
              <input
                type="text"
                className="input-base"
                placeholder="Search or select HCP..."
                value={form.hcpName || hcpSearch}
                readOnly
                disabled
              />
            </div>
          </div>
          
          <div className="form-group">
            <label>Interaction Type</label>
            <div className="select-wrapper">
              <select 
                className="input-base custom-select" 
                name="interactionType"
                value={form.interactionType}
                disabled
              >
                <option value="Meeting">Meeting</option>
                <option value="Call">Call</option>
                <option value="Video Call">Video Call</option>
                <option value="Email">Email</option>
                <option value="Conference">Conference</option>
              </select>
              <ChevronDown className="select-icon" size={16} />
            </div>
          </div>
        </div>

        {/* ROW 2: Date and Time */}
        <div className="form-row">
          <div className="form-group">
            <label>Date</label>
            <div className="input-icon-wrapper">
              <input 
                type="date" 
                className="input-base" 
                name="date"
                value={form.date}
                readOnly
                required
              />
              <Calendar className="input-icon" size={16} />
            </div>
          </div>
          
          <div className="form-group">
            <label>Time</label>
            <div className="input-icon-wrapper">
              <input 
                type="time" 
                className="input-base" 
                name="time"
                value={form.time}
                readOnly
              />
              <Clock className="input-icon" size={16} />
            </div>
          </div>
        </div>

        {/* ROW 3: Attendees */}
        <div className="form-group">
          <label>Attendees</label>
          <input 
            type="text" 
            className="input-base" 
            placeholder="Enter names or search..." 
            name="attendees"
            readOnly
          />
        </div>

        {/* ROW 4: Topics */}
        <div className="form-group">
          <label>Topics Discussed</label>
          <div className="textarea-wrapper">
            <textarea 
              className="input-base" 
              rows="3" 
              placeholder="Enter key discussion points..."
              name="topicsDiscussed"
              value={form.topicsDiscussed}
              readOnly
            ></textarea>
            <button type="button" className="voice-btn" title="Summarize from voice note">
              <Mic size={18} />
            </button>
          </div>
          <button type="button" className="btn-voice-summarize">
            <Sparkles size={14} />
            <span>Summarize from Voice Note (Requires Consent)</span>
          </button>
        </div>

        {/* Materials Section */}
        <div className="section-divider"></div>
        <div className="form-section">
          <h4 className="section-title">Materials Shared / Samples Distributed</h4>
          
          <div className="materials-box">
            <div className="box-header">
              <span>Materials Shared</span>
              <button type="button" className="btn-outline btn-sm">
                <Search size={14} /> Search/Add
              </button>
            </div>
            <div className="box-content empty-state">
              No materials added.
            </div>
          </div>

          <div className="materials-box mt-3">
            <div className="box-header">
              <span>Samples Distributed</span>
              <button type="button" className="btn-outline btn-sm">
                <Plus size={14} /> Add Sample
              </button>
            </div>
            <div className="box-content empty-state">
              No samples added.
            </div>
          </div>
        </div>

        {/* Sentiment Section */}
        <div className="form-section mt-4">
          <label className="section-label">Observed/Inferred HCP Sentiment</label>
          <div className="sentiment-options">
            <label className={`sentiment-radio ${form.sentiment === 'Positive' ? 'active pos' : ''}`}>
              <input type="radio" name="sentiment" value="Positive" checked={form.sentiment === 'Positive'} disabled />
              <Smile size={20} className="icon-pos" />
              <span>Positive</span>
            </label>
            <label className={`sentiment-radio ${form.sentiment === 'Neutral' ? 'active neu' : ''}`}>
              <input type="radio" name="sentiment" value="Neutral" checked={form.sentiment === 'Neutral'} disabled />
              <Meh size={20} className="icon-neu" />
              <span>Neutral</span>
            </label>
            <label className={`sentiment-radio ${form.sentiment === 'Negative' ? 'active neg' : ''}`}>
              <input type="radio" name="sentiment" value="Negative" checked={form.sentiment === 'Negative'} disabled />
              <Frown size={20} className="icon-neg" />
              <span>Negative</span>
            </label>
          </div>
        </div>

        {/* Outcomes */}
        <div className="form-group mt-4">
          <label>Outcomes</label>
          <textarea 
            className="input-base" 
            rows="2" 
            placeholder="Key outcomes or agreements..."
            name="outcomes"
            value={form.outcomes}
            readOnly
          ></textarea>
        </div>

        {/* Follow Ups */}
        <div className="form-group">
          <label>Follow-up Actions</label>
          <textarea 
            className="input-base" 
            rows="2" 
            placeholder="Enter next steps or tasks..."
            name="followUpActions"
            value={form.followUpActions}
            readOnly
          ></textarea>
        </div>

        {/* AI Suggestions (Only show if populated) */}
        {form.aiSuggestions && form.aiSuggestions.length > 0 && (
          <div className="ai-suggestions-box">
            <span className="ai-label">AI Suggested Follow-ups:</span>
            <div className="suggestions-list">
              {form.aiSuggestions.map((suggestion, idx) => (
                <div key={idx} className="suggestion-item">
                  <Plus size={14} className="text-accent" />
                  <span>{suggestion}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Submit */}
        <div className="form-footer">
          <button type="submit" className="btn-primary btn-submit" disabled={loading}>
            {loading ? <Loader2 className="animate-spin" size={18} /> : <Save size={18} />}
            <span>Log Interaction</span>
          </button>
        </div>
      </form>
    </div>
  );
};

export default InteractionForm;
