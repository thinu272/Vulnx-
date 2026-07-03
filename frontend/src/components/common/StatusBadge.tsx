import React from 'react';
import { Chip } from '@mui/material';
import type { ScanStatus } from '../../types';

const MAP: Record<ScanStatus, { label: string; color: string }> = {
  queued:    { label: 'Queued',    color: '#6b7280' },
  running:   { label: 'Running',   color: '#0ea5e9' },
  completed: { label: 'Completed', color: '#10b981' },
  failed:    { label: 'Failed',    color: '#ef4444' },
  stopped:   { label: 'Stopped',   color: '#f59e0b' },
};

export const StatusBadge: React.FC<{ status: ScanStatus | string }> = ({ status }) => {
  const cfg = MAP[status as ScanStatus] ?? { label: status, color: '#6b7280' };
  return (
    <Chip label={cfg.label} size="small"
      sx={{ bgcolor: cfg.color + '22', color: cfg.color, border: `1px solid ${cfg.color}44`, fontWeight: 600 }} />
  );
};
