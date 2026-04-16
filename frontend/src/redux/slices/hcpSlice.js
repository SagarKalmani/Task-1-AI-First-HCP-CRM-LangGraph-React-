import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axios';

export const fetchHCPs = createAsyncThunk('hcps/fetchHCPs', async (searchQuery = '') => {
  const response = await api.get(`/hcps${searchQuery ? `?search=${searchQuery}` : ''}`);
  return response.data;
});

const hcpSlice = createSlice({
  name: 'hcps',
  initialState: {
    list: [],
    loading: false,
    error: null,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchHCPs.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchHCPs.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      })
      .addCase(fetchHCPs.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      });
  },
});

export default hcpSlice.reducer;
