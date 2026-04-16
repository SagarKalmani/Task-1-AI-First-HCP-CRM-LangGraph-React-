import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axios';
import { populateFormFromAI } from './interactionSlice';

export const sendChatMessage = createAsyncThunk(
  'chat/sendMessage',
  async ({ message, sessionId }, { dispatch }) => {
    const response = await api.post('/agent/chat', { message, session_id: sessionId });
    const data = response.data;
    
    // Auto-populate form from interaction_data (returned by tool results from DB)
    if (data.interaction_data) {
      dispatch(populateFormFromAI(data.interaction_data));
    }
    
    // Also parse tool_calls args for edit_interaction to immediately reflect changes
    // This catches cases where the AI edits specific fields (e.g., sentiment from Neutral -> Negative)
    if (data.tool_calls && data.tool_calls.length > 0) {
      for (const tc of data.tool_calls) {
        if (tc.tool === 'edit_interaction' && tc.args) {
          // Map edit_interaction args to form field names
          const updates = {};
          if (tc.args.hcp_name) updates.hcp_name = tc.args.hcp_name;
          if (tc.args.interaction_type) updates.interaction_type = tc.args.interaction_type;
          if (tc.args.topics) updates.topics_discussed = tc.args.topics;
          if (tc.args.sentiment) updates.sentiment = tc.args.sentiment;
          if (tc.args.outcomes) updates.outcomes = tc.args.outcomes;
          if (tc.args.follow_up_actions) updates.follow_up_actions = tc.args.follow_up_actions;
          dispatch(populateFormFromAI(updates));
        }
        if (tc.tool === 'log_interaction' && tc.args) {
          // Also map log_interaction args as a fallback in case interaction_data is missing
          const updates = {};
          if (tc.args.hcp_name) updates.hcp_name = tc.args.hcp_name;
          if (tc.args.interaction_type) updates.interaction_type = tc.args.interaction_type;
          if (tc.args.interaction_date) updates.date = tc.args.interaction_date;
          if (tc.args.topics) updates.topics_discussed = tc.args.topics;
          if (tc.args.sentiment) updates.sentiment = tc.args.sentiment;
          dispatch(populateFormFromAI(updates));
        }
      }
    }
    
    return data;
  }
);

const chatSlice = createSlice({
  name: 'chat',
  initialState: {
    sessionId: null,
    messages: [
      { role: 'assistant', content: "Hi! I'm your AI assistant. You can log an interaction naturally by saying e.g. 'I met with Dr. Sharma today to discuss OncoBoost. He was very positive and I left some samples.' I can also retrieve previous interactions, edit them, or suggest follow-ups!" }
    ],
    loading: false,
    error: null,
  },
  reducers: {
    addUserMessage: (state, action) => {
      state.messages.push({ role: 'user', content: action.payload });
    },
    clearChat: (state) => {
      state.sessionId = null;
      state.messages = [
        { role: 'assistant', content: "Hi! I'm your AI assistant. You can log an interaction naturally by saying e.g. 'I met with Dr. Sharma today to discuss OncoBoost. He was very positive and I left some samples.' I can also retrieve previous interactions, edit them, or suggest follow-ups!" }
      ];
    }
  },
  extraReducers: (builder) => {
    builder
      .addCase(sendChatMessage.pending, (state) => {
        state.loading = true;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.sessionId = action.payload.session_id;
        state.messages.push({ role: 'assistant', content: action.payload.response });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
        state.messages.push({ 
          role: 'assistant', 
          content: "Sorry, I encountered an error connecting to the AI agent. Please try again." 
        });
      });
  },
});

export const { addUserMessage, clearChat } = chatSlice.actions;
export default chatSlice.reducer;
