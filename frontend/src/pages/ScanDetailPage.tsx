import React, { useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  Box, Typography, Grid, Card, CardContent, LinearProgress, Chip,
  Table, TableHead, TableRow, TableCell, TableBody, Button, IconButton, Tooltip,
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import AssessmentIcon from '@mui/icons-material/Assessment';
import { useQuery } from '@tanstack/react-query';
import { scansApi, reportsApi } from '../api/queries';
import { StatusBadge } from '../components/common/StatusBadge';
import { SeverityBadge } from '../components/common/SeverityBadge';
import toast from 'react-hot-toast';

export const ScanDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const nav = useNavigate();
  const wsRef = useRef<WebSocket | null>(null);

  const { data: scan, refetch } = useQuery({ queryKey: ['scan', id], queryFn: () => scansApi.get(id!) });
  const { data: jobs = [] } = useQuery({ queryKey: ['scan-jobs', id], queryFn: () => scansApi.jobs(id!), refetchInterval: 5000 });

  // WebSocket real-time updates
  useEffect(() => {
    if (!id) return;
    const token = localStorage.getItem('access_token');
    const wsUrl = `${window.location.protocol === 'https:' ? 'wss' : 'ws'}://${window.location.host}/api/v1/scans/${id}/ws?token=${token}`;
    const ws = new WebSocket(wsUrl);
    ws.onmessage = () => refetch();
    ws.onerror = () => {};
    wsRef.current = ws;
    return () => ws.close();
  }, [id]);

  const handleDownloadReport = async (format: string) => {
    try {
      const { task_id } = await reportsApi.generate(id!, format);
      toast.success(`${format.toUpperCase()} report queued (task: ${task_id.slice(0, 8)}…)`);
    } catch { toast.error('Failed to generate report'); }
  };

  if (!scan) return <LinearProgress />;

  const SEV_COLORS: Record<string, string> = { critical: '#b91c1c', high: '#ef4444', medium: '#d97706', low: '#2563eb', info: '#64748b' };

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1} mb={3}>
        <IconButton onClick={() => nav('/scans')}><ArrowBackIcon /></IconButton>
        <Box flex={1}>
          <Box display="flex" alignItems="center" gap={1.5}>
            <Typography variant="h5" fontWeight={800}>
              {scan.scan_type.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase())}
            </Typography>
            <StatusBadge status={scan.status} />
          </Box>
          <Typography color="text.secondary" fontSize="0.875rem">Scan ID: {scan.id}</Typography>
        </Box>
        <Box display="flex" gap={1}>
          {['pdf','xlsx','csv','json'].map(fmt => (
            <Button key={fmt} size="small" variant="outlined" startIcon={<AssessmentIcon />}
              onClick={() => handleDownloadReport(fmt)} disabled={scan.status !== 'completed'}>
              {fmt.toUpperCase()}
            </Button>
          ))}
        </Box>
      </Box>

      {/* Progress */}
      {(scan.status === 'running' || scan.status === 'queued') && (
        <Card sx={{ mb: 3, border: '1px solid #0ea5e944' }}>
          <CardContent>
            <Box display="flex" justifyContent="space-between" mb={1}>
              <Typography fontWeight={600}>Scan Progress</Typography>
              <Typography color="primary.main" fontWeight={700}>{scan.progress_percent}%</Typography>
            </Box>
            <LinearProgress variant="determinate" value={scan.progress_percent}
              sx={{ borderRadius: 1, height: 8, bgcolor: '#1f2937',
                '& .MuiLinearProgress-bar': { background: 'linear-gradient(90deg, #0ea5e9, #6366f1)' } }} />
          </CardContent>
        </Card>
      )}

      <Grid container spacing={2} mb={3}>
        {Object.entries(scan.findings_summary).map(([sev, count]) => (
          <Grid item xs={6} sm={4} md={2} key={sev}>
            <Card>
              <CardContent sx={{ textAlign: 'center', py: 2 }}>
                <Typography variant="h4" fontWeight={800} sx={{ color: SEV_COLORS[sev] ?? '#64748b' }}>{count}</Typography>
                <Typography variant="caption" color="text.secondary" sx={{ textTransform: 'capitalize' }}>{sev}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      {/* Scanner Jobs */}
      <Card>
        <CardContent>
          <Typography variant="h6" fontWeight={700} mb={2}>Scanner Jobs</Typography>
          <Table size="small">
            <TableHead>
              <TableRow>
                <TableCell sx={{ fontWeight: 700 }}>Scanner</TableCell>
                <TableCell sx={{ fontWeight: 700 }}>Status</TableCell>
                <TableCell sx={{ fontWeight: 700 }}>Findings</TableCell>
                <TableCell sx={{ fontWeight: 700 }}>Duration</TableCell>
                <TableCell sx={{ fontWeight: 700 }}>Details</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(jobs as any[]).map(job => (
                <TableRow key={job.id}>
                  <TableCell><Typography fontSize="0.875rem" fontWeight={600}>{job.scanner}</Typography></TableCell>
                  <TableCell><StatusBadge status={job.status} /></TableCell>
                  <TableCell><Typography fontSize="0.875rem">{job.findings_count}</Typography></TableCell>
                  <TableCell>
                    <Typography fontSize="0.8rem" color="text.secondary">
                      {job.duration_seconds ? `${job.duration_seconds.toFixed(1)}s` : '—'}
                    </Typography>
                  </TableCell>
                  <TableCell>
                    {job.error_message && (
                      <Typography fontSize="0.75rem" color="error.main" noWrap sx={{ maxWidth: 220 }}>
                        {job.error_message}
                      </Typography>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </Box>
  );
};
