import React from 'react';
import { Chip } from '@mui/material';
import type { Severity } from '../../types';

const COLORS: Record<Severity, 'error' | 'warning' | 'info' | 'default' | 'success'> = {
  critical: 'error', high: 'error', medium: 'warning', low: 'info', info: 'default',
};
const SHADES: Record<Severity, string> = {
  critical: '#7f1d1d', high: '#b91c1c', medium: '#d97706', low: '#2563eb', info: '#475569',
};

export const SeverityBadge: React.FC<{ severity: Severity; size?: 'small' | 'medium' }> = ({ severity, size = 'small' }) => (
  <Chip
    label={severity.toUpperCase()}
    size={size}
    sx={{ bgcolor: SHADES[severity], color: '#fff', fontWeight: 700, fontSize: '0.65rem', letterSpacing: '0.05em' }}
  />
);
