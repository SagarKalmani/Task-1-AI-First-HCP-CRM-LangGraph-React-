import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axios';

export const fetchSamples = createAsyncThunk('samples/fetchSamples', async () => {
  const response = await api.get('/samples');
  return response.data;
});

const sampleSlice = createSlice({
  name: 'samples',
  initialState: {
    list: [],
    loading: false,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchSamples.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      });
  },
});

export default sampleSlice.reducer;
