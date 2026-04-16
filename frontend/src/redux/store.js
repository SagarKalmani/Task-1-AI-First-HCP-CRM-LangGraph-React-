import { configureStore } from '@reduxjs/toolkit';
import hcpReducer from './slices/hcpSlice';
import interactionReducer from './slices/interactionSlice';
import chatReducer from './slices/chatSlice';
import materialReducer from './slices/materialSlice';
import sampleReducer from './slices/sampleSlice';

export const store = configureStore({
  reducer: {
    hcps: hcpReducer,
    interactions: interactionReducer,
    chat: chatReducer,
    materials: materialReducer,
    samples: sampleReducer,
  },
});
