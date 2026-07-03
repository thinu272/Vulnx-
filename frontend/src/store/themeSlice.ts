import { createSlice } from '@reduxjs/toolkit';
const stored = localStorage.getItem('theme') as 'dark' | 'light' | null;
const themeSlice = createSlice({
  name: 'theme',
  initialState: { mode: stored ?? 'dark' as 'dark' | 'light' },
  reducers: {
    toggleTheme(state) {
      state.mode = state.mode === 'dark' ? 'light' : 'dark';
      localStorage.setItem('theme', state.mode);
    },
  },
});
export const { toggleTheme } = themeSlice.actions;
export default themeSlice.reducer;
