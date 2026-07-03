import { createTheme, alpha } from '@mui/material/styles';

const BRAND = { main: '#0ea5e9', dark: '#0284c7', light: '#38bdf8' };

export const darkTheme = createTheme({
  palette: {
    mode: 'dark',
    primary: BRAND,
    background: { default: '#0b1120', paper: '#111827' },
    divider: '#1f2937',
    text: { primary: '#f1f5f9', secondary: '#94a3b8' },
  },
  shape: { borderRadius: 10 },
  typography: { fontFamily: 'Inter, system-ui, sans-serif' },
  components: {
    MuiCard: { styleOverrides: { root: { backgroundImage: 'none', border: '1px solid #1f2937' } } },
    MuiPaper: { styleOverrides: { root: { backgroundImage: 'none', border: '1px solid #1f2937' } } },
    MuiButton: { styleOverrides: { root: { textTransform: 'none', fontWeight: 600 } } },
    MuiChip: { styleOverrides: { root: { fontWeight: 600 } } },
  },
});

export const lightTheme = createTheme({
  palette: {
    mode: 'light',
    primary: BRAND,
    background: { default: '#f8fafc', paper: '#ffffff' },
    divider: '#e2e8f0',
  },
  shape: { borderRadius: 10 },
  typography: { fontFamily: 'Inter, system-ui, sans-serif' },
  components: {
    MuiButton: { styleOverrides: { root: { textTransform: 'none', fontWeight: 600 } } },
    MuiChip: { styleOverrides: { root: { fontWeight: 600 } } },
  },
});
