import React, { useEffect } from 'react';
import { RouterProvider } from 'react-router-dom';
import { ThemeProvider, CssBaseline } from '@mui/material';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { Toaster } from 'react-hot-toast';
import { router } from './app/router';
import { darkTheme, lightTheme } from './theme/muiTheme';
import { useAppSelector } from './hooks/useAppDispatch';

const queryClient = new QueryClient({ defaultOptions: { queries: { retry: 1, staleTime: 10000 } } });

const App: React.FC = () => {
  const mode = useAppSelector(s => s.theme.mode);
  useEffect(() => {
    document.documentElement.classList.toggle('dark', mode === 'dark');
  }, [mode]);

  return (
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={mode === 'dark' ? darkTheme : lightTheme}>
        <CssBaseline />
        <Toaster position="top-right" toastOptions={{ style: { background: mode === 'dark' ? '#111827' : '#fff', color: mode === 'dark' ? '#f1f5f9' : '#0f172a' } }} />
        <RouterProvider router={router} />
      </ThemeProvider>
    </QueryClientProvider>
  );
};

export default App;
