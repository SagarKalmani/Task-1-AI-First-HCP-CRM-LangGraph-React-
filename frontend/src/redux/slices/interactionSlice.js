import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axios';

export const fetchInteractions = createAsyncThunk('interactions/fetchInteractions', async (hcpId = '') => {
  const response = await api.get(`/interactions${hcpId ? `?hcp_id=${hcpId}` : ''}`);
  return response.data;
});

export const createInteraction = createAsyncThunk('interactions/createInteraction', async (data) => {
  const response = await api.post('/interactions', data);
  return response.data;
});

export const updateInteraction = createAsyncThunk('interactions/updateInteraction', async ({ id, data }) => {
  const response = await api.put(`/interactions/${id}`, data);
  return response.data;
});

const formInitialState = {
  hcpId: null,
  hcpName: '',
  interactionType: 'Meeting',
  date: new Date().toISOString().split('T')[0],
  time: '',
  attendees: [],
  topicsDiscussed: '',
  materialsShared: [],
  samplesDistributed: [],
  sentiment: 'Neutral',
  outcomes: '',
  followUpActions: '',
  aiSuggestions: [],
};

const interactionSlice = createSlice({
  name: 'interactions',
  initialState: {
    list: [],
    loading: false,
    error: null,
    form: { ...formInitialState }
  },
  reducers: {
    updateForm: (state, action) => {
      state.form = { ...state.form, ...action.payload };
    },
    resetForm: (state) => {
      state.form = { ...formInitialState };
    },
    populateFormFromAI: (state, action) => {
      // AI returns payload with slightly different keys mapped directly to state.
      const data = action.payload;
      if (data.hcp_id) state.form.hcpId = data.hcp_id;
      if (data.hcp_name) state.form.hcpName = data.hcp_name;
      if (data.interaction_type) state.form.interactionType = data.interaction_type;
      if (data.date) state.form.date = data.date;
      if (data.time) state.form.time = data.time;
      if (data.topics_discussed) state.form.topicsDiscussed = data.topics_discussed;
      if (data.sentiment) state.form.sentiment = data.sentiment;
      if (data.outcomes) state.form.outcomes = data.outcomes;
      if (data.follow_up_actions) state.form.followUpActions = data.follow_up_actions;
      if (data.suggestions) state.form.aiSuggestions = data.suggestions;
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchInteractions.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      })
      .addCase(createInteraction.fulfilled, (state, action) => {
        state.list.unshift(action.payload);
      })
      .addCase(updateInteraction.fulfilled, (state, action) => {
        const index = state.list.findIndex(i => i.id === action.payload.id);
        if (index !== -1) {
          state.list[index] = action.payload;
        }
      });
  },
});

export const { updateForm, resetForm, populateFormFromAI } = interactionSlice.actions;
export default interactionSlice.reducer;
