import React from 'react';
import { Box } from '@mui/material';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { TopBar } from './TopBar';

export const AppLayout: React.FC = () => (
  <Box display="flex" minHeight="100vh" bgcolor="background.default">
    <Sidebar />
    <Box flex={1} display="flex" flexDirection="column" minWidth={0}>
      <TopBar />
      <Box component="main" flex={1} p={3} overflow="auto">
        <Outlet />
      </Box>
    </Box>
  </Box>
);
