import React from 'react';
import { Box, CircularProgress, Typography } from '@mui/material';
export const LoadingSpinner: React.FC<{ message?: string }> = ({ message }) => (
  <Box display="flex" flexDirection="column" alignItems="center" justifyContent="center" py={8} gap={2}>
    <CircularProgress size={40} />
    {message && <Typography color="text.secondary">{message}</Typography>}
  </Box>
);
