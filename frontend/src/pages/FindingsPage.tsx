import React, { useState } from 'react';
import {
  Box, Typography, Table, TableHead, TableBody, TableRow, TableCell,
  TableContainer, Paper, Chip, TextField, MenuItem, Select, FormControl,
  InputLabel, Grid, Card, CardContent, LinearProgress,
} from '@mui/material';
import BugReportIcon from '@mui/icons-material/BugReport';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import { useQuery } from '@tanstack/react-query';
import { findingsApi } from '../api/queries';
import { SeverityBadge } from '../components/common/SeverityBadge';
import type { Finding } from '../types';

export const FindingsPage: React.FC = () => {
  const [severity, setSeverity] = useState('');
  const [status, setStatus] = useState('');
  const [search, setSearch] = useState('');
  const { data: findings = [], isLoading } = useQuery({ queryKey: ['findings', { severity, status, search }],
    queryFn: () => findingsApi.list({ severity: severity || undefined, status: status || undefined, search: search || undefined }),
  });
  const { data: stats = {} } = useQuery({ queryKey: ['findings-stats'], queryFn: findingsApi.stats });

  const statCards = [
    { label: 'Total', value: stats.total ?? 0, color: '#0ea5e9' },
    { label: 'Critical', value: stats.critical ?? 0, color: '#b91c1c' },
    { label: 'High', value: stats.high ?? 0, color: '#ef4444' },
    { label: 'Medium', value: stats.medium ?? 0, color: '#d97706' },
    { label: 'Low', value: stats.low ?? 0, color: '#2563eb' },
    { label: 'Open', value: stats.open ?? 0, color: '#f59e0b' },
    { label: 'Fixed', value: stats.fixed ?? 0, color: '#10b981' },
  ];

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1.5} mb={3}>
        <BugReportIcon color="primary" sx={{ fontSize: 28 }} />
        <Box>
          <Typography variant="h4" fontWeight={800}>Findings</Typography>
          <Typography color="text.secondary">Centralized vulnerability inventory and status tracking</Typography>
        </Box>
      </Box>

      {/* Stats cards */}
      <Grid container spacing={1.5} mb={3}>
        {statCards.map(c => (
          <Grid item xs={6} sm={4} md={3} lg={2} key={c.label}>
            <Card>
              <CardContent sx={{ p: 1.5, textAlign: 'center' }}>
                <Typography variant="h5" fontWeight={800} sx={{ color: c.color }}>{c.value}</Typography>
                <Typography variant="caption" color="text.secondary" fontSize="0.7rem">{c.label}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Filters */}
      <Box display="flex" gap={2} mb={3} sx={{ overflowX: 'auto', pb: 1 }}>
        <TextField size="small" label="Search" placeholder="Title / Description"
          value={search} onChange={e => setSearch(e.target.value)} sx={{ minWidth: 200 }} />
        <FormControl size="small" sx={{ minWidth: 150 }}>
          <InputLabel>Severity</InputLabel>
          <Select value={severity} label="Severity" onChange={e => setSeverity(e.target.value)}>
            <MenuItem value="">All Severities</MenuItem>
            {['critical','high','medium','low','info'].map(s => <MenuItem key={s} value={s}>{s.toUpperCase()}</MenuItem>)}
          </Select>
        </FormControl>
        <FormControl size="small" sx={{ minWidth: 150 }}>
          <InputLabel>Status</InputLabel>
          <Select value={status} label="Status" onChange={e => setStatus(e.target.value)}>
            <MenuItem value="">All Status</MenuItem>
            {['open','confirmed','fixed','ignored','false_positive'].map(s => <MenuItem key={s} value={s}>{s.replace('_',' ')}</MenuItem>)}
          </Select>
        </FormControl>
      </Box>

      {isLoading && <LinearProgress sx={{ mb: 2, borderRadius: 1 }} />}

      {/* Table */}
      <TableContainer component={Paper} variant="outlined">
        <Table size="small">
          <TableHead>
            <TableRow sx={{ '& th': { fontWeight: 700, color: 'text.secondary', fontSize: '0.75rem', letterSpacing: '0.05em', textTransform: 'uppercase', py: 1 } }}>
              <TableCell>Title</TableCell>
              <TableCell>Severity</TableCell>
              <TableCell>Scanner</TableCell>
              <TableCell>CVSS / CVE</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Discovered</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {(findings as Finding[]).map(f => (
              <TableRow key={f.id} hover sx={{ '&:hover': { bgcolor: 'action.hover' } }}>
                <TableCell>
                  <Box>
                    <Typography fontSize="0.875rem" fontWeight={600} noWrap>{f.title}</Typography>
                    <Typography fontSize="0.75rem" color="text.secondary" noWrap maxWidth={300}>{f.evidence}</Typography>
                  </Box>
                </TableCell>
                <TableCell><SeverityBadge severity={f.severity} /></TableCell>
                <TableCell><Chip label={f.scanner} size="small" sx={{ fontSize: '0.65rem' }} /></TableCell>
                <TableCell>
                  <Typography fontSize="0.8rem" color="text.secondary">
                    {f.cvss_score !== undefined && `CVSS ${f.cvss_score.toFixed(1)}`}
                    {f.cve && ` / ${f.cve}`}
                  </Typography>
                </TableCell>
                <TableCell>
                  <Chip label={f.status.replace('_', ' ')} size="small" variant="outlined" sx={{ fontSize: '0.65rem' }} />
                </TableCell>
                <TableCell>
                  <Typography fontSize="0.75rem" color="text.secondary">
                    {new Date(f.created_at).toLocaleDateString()}
                  </Typography>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
        {findings.length === 0 && !isLoading && (
          <Box textAlign="center" py={6} display="flex" flexDirection="column" alignItems="center" gap={1}>
            <CheckCircleIcon color="success" sx={{ fontSize: 40 }} />
            <Typography color="text.secondary">No findings match your filters. Great job!</Typography>
          </Box>
        )}
      </TableContainer>
    </Box>
  );
};
