import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import type { User } from '../types';

interface AuthState { user: User | null; isAuthenticated: boolean; }
const initial: AuthState = {
  user: null,
  isAuthenticated: !!localStorage.getItem('access_token'),
};

const authSlice = createSlice({
  name: 'auth', initialState: initial,
  reducers: {
    setCredentials(state, { payload }: PayloadAction<{ user: User; access_token: string; refresh_token: string }>) {
      state.user = payload.user;
      state.isAuthenticated = true;
      localStorage.setItem('access_token', payload.access_token);
      localStorage.setItem('refresh_token', payload.refresh_token);
    },
    setUser(state, { payload }: PayloadAction<User>) { state.user = payload; },
    logout(state) {
      state.user = null; state.isAuthenticated = false;
      localStorage.clear();
    },
  },
});
export const { setCredentials, setUser, logout } = authSlice.actions;
export default authSlice.reducer;
