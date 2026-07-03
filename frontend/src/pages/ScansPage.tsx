import React, { useState } from 'react';
import {
  Box, Typography, Button, Table, TableBody, TableCell, TableContainer,
  TableHead, TableRow, Paper, IconButton, Tooltip, LinearProgress, Chip,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import StopIcon from '@mui/icons-material/Stop';
import OpenInNewIcon from '@mui/icons-material/OpenInNew';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { scansApi } from '../api/queries';
import { useNavigate } from 'react-router-dom';
import { StatusBadge } from '../components/common/StatusBadge';
import toast from 'react-hot-toast';
import type { Scan } from '../types';

export const ScansPage: React.FC = () => {
  const nav = useNavigate();
  const qc = useQueryClient();
  const { data: scans = [], isLoading } = useQuery({
    queryKey: ['scans'], queryFn: () => scansApi.list(), refetchInterval: 10000,
  });

  const stopMut = useMutation({
    mutationFn: (id: string) => scansApi.stop(id),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['scans'] }); toast.success('Scan stopped'); },
  });

  const SEV_COLORS: Record<string, string> = { critical: '#b91c1c', high: '#ef4444', medium: '#d97706', low: '#2563eb' };

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" fontWeight={800}>Scans</Typography>
          <Typography color="text.secondary">Manage and monitor your security assessments</Typography>
        </Box>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => nav('/scans/new')}>New Scan</Button>
      </Box>

      {isLoading && <LinearProgress sx={{ mb: 2, borderRadius: 1 }} />}

      <TableContainer component={Paper} variant="outlined">
        <Table>
          <TableHead>
            <TableRow sx={{ '& th': { fontWeight: 700, color: 'text.secondary', fontSize: '0.75rem', letterSpacing: '0.05em', textTransform: 'uppercase' } }}>
              <TableCell>Scan Type</TableCell>
              <TableCell>Scanners</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Progress</TableCell>
              <TableCell>Findings</TableCell>
              <TableCell>Created</TableCell>
              <TableCell align="right">Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {(scans as Scan[]).map(scan => (
              <TableRow key={scan.id} hover sx={{ cursor: 'pointer' }} onClick={() => nav(`/scans/${scan.id}`)}>
                <TableCell>
                  <Typography fontSize="0.875rem" fontWeight={600}>
                    {scan.scan_type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Box display="flex" flexWrap="wrap" gap={0.5} onClick={e => e.stopPropagation()}>
                    {scan.scanners.slice(0, 3).map(s => <Chip key={s} label={s} size="small" sx={{ fontSize: '0.65rem' }} />)}
                    {scan.scanners.length > 3 && <Chip label={`+${scan.scanners.length - 3}`} size="small" />}
                  </Box>
                </TableCell>
                <TableCell><StatusBadge status={scan.status} /></TableCell>
                <TableCell sx={{ minWidth: 120 }}>
                  <Box display="flex" alignItems="center" gap={1}>
                    <LinearProgress variant="determinate" value={scan.progress_percent}
                      sx={{ flex: 1, borderRadius: 1, height: 6, bgcolor: '#1f2937',
                        '& .MuiLinearProgress-bar': { bgcolor: scan.status === 'failed' ? '#ef4444' : '#0ea5e9' } }} />
                    <Typography fontSize="0.75rem" color="text.secondary" minWidth={32}>{scan.progress_percent}%</Typography>
                  </Box>
                </TableCell>
                <TableCell>
                  <Box display="flex" gap={0.5}>
                    {['critical','high','medium','low'].map(s => {
                      const count = scan.findings_summary[s] ?? 0;
                      return count > 0 ? (
                        <Typography key={s} fontSize="0.75rem" fontWeight={700} sx={{ color: SEV_COLORS[s] }}>
                          {count}{s[0].toUpperCase()}
                        </Typography>
                      ) : null;
                    })}
                    {!Object.values(scan.findings_summary).some(v => v > 0) && <Typography fontSize="0.75rem" color="text.secondary">—</Typography>}
                  </Box>
                </TableCell>
                <TableCell>
                  <Typography fontSize="0.8rem" color="text.secondary">
                    {new Date(scan.created_at).toLocaleDateString()}
                  </Typography>
                </TableCell>
                <TableCell align="right" onClick={e => e.stopPropagation()}>
                  <Box display="flex" gap={0.5} justifyContent="flex-end">
                    {(scan.status === 'running' || scan.status === 'queued') && (
                      <Tooltip title="Stop scan">
                        <IconButton size="small" color="error" onClick={() => stopMut.mutate(scan.id)}>
                          <StopIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    )}
                    <Tooltip title="View details">
                      <IconButton size="small" onClick={() => nav(`/scans/${scan.id}`)}>
                        <OpenInNewIcon fontSize="small" />
                      </IconButton>
                    </Tooltip>
                  </Box>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {scans.length === 0 && !isLoading && (
          <Box textAlign="center" py={6}>
            <Typography color="text.secondary" mb={2}>No scans yet. Launch your first scan to get started.</Typography>
            <Button variant="contained" startIcon={<AddIcon />} onClick={() => nav('/scans/new')}>New Scan</Button>
          </Box>
        )}
      </TableContainer>
    </Box>
  );
};
