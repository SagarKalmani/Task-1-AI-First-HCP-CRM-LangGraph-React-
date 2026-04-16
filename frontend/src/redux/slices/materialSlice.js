import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import api from '../../api/axios';

export const fetchMaterials = createAsyncThunk('materials/fetchMaterials', async () => {
  const response = await api.get('/materials');
  return response.data;
});

const materialSlice = createSlice({
  name: 'materials',
  initialState: {
    list: [],
    loading: false,
  },
  reducers: {},
  extraReducers: (builder) => {
    builder
      .addCase(fetchMaterials.fulfilled, (state, action) => {
        state.loading = false;
        state.list = action.payload;
      });
  },
});

export default materialSlice.reducer;
