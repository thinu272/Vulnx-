import React from 'react';
import { Grid, Typography, Box, Skeleton } from '@mui/material';
import { useQuery } from '@tanstack/react-query';
import BugReportIcon from '@mui/icons-material/BugReport';
import RadarIcon from '@mui/icons-material/Radar';
import DeviceHubIcon from '@mui/icons-material/DeviceHub';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import ErrorIcon from '@mui/icons-material/Error';
import WarningIcon from '@mui/icons-material/Warning';
import InfoIcon from '@mui/icons-material/Info';
import { dashboardApi } from '../api/queries';
import { StatCard } from '../components/common/StatCard';
import { RiskTrendChart } from '../components/dashboard/RiskTrendChart';
import { VulnDistChart } from '../components/dashboard/VulnDistChart';
import { ScannerPerfChart } from '../components/dashboard/ScannerPerfChart';
import { StatusBadge } from '../components/common/StatusBadge';
import type { ScanStatus } from '../types';

export const DashboardPage: React.FC = () => {
  const { data, isLoading } = useQuery({ queryKey: ['dashboard'], queryFn: dashboardApi.get, refetchInterval: 30000 });

  const cards = [
    { title: 'Total Assets',      value: data?.cards.total_assets ?? 0,    icon: <DeviceHubIcon />,    color: '#0ea5e9' },
    { title: 'Active Scans',      value: data?.cards.active_scans ?? 0,    icon: <RadarIcon />,        color: '#6366f1' },
    { title: 'Critical Findings', value: data?.cards.critical ?? 0,        icon: <ErrorIcon />,        color: '#b91c1c' },
    { title: 'High Findings',     value: data?.cards.high ?? 0,            icon: <BugReportIcon />,    color: '#ef4444' },
    { title: 'Medium Findings',   value: data?.cards.medium ?? 0,          icon: <WarningIcon />,      color: '#d97706' },
    { title: 'Low Findings',      value: data?.cards.low ?? 0,             icon: <InfoIcon />,         color: '#2563eb' },
    { title: 'Completed Scans',   value: data?.cards.completed_scans ?? 0, icon: <CheckCircleIcon />,  color: '#10b981' },
  ];

  return (
    <Box>
      <Typography variant="h4" fontWeight={800} mb={0.5}>Security Dashboard</Typography>
      <Typography color="text.secondary" mb={3}>Real-time vulnerability intelligence across your attack surface</Typography>

      {/* Stat cards */}
      <Grid container spacing={2} mb={3}>
        {cards.map(c => (
          <Grid item xs={12} sm={6} md={4} lg={3} key={c.title}>
            <StatCard {...c} loading={isLoading} />
          </Grid>
        ))}
      </Grid>

      {/* Charts row */}
      <Grid container spacing={2} mb={3}>
        <Grid item xs={12} lg={8}>
          {isLoading ? <Skeleton variant="rectangular" height={320} sx={{ borderRadius: 2 }} /> :
            <RiskTrendChart data={data?.charts.risk_trend ?? []} />}
        </Grid>
        <Grid item xs={12} lg={4}>
          {isLoading ? <Skeleton variant="rectangular" height={320} sx={{ borderRadius: 2 }} /> :
            <VulnDistChart data={data?.charts.vulnerability_distribution ?? []} />}
        </Grid>
      </Grid>

      <Grid container spacing={2}>
        <Grid item xs={12} md={6}>
          {isLoading ? <Skeleton variant="rectangular" height={280} sx={{ borderRadius: 2 }} /> :
            <ScannerPerfChart data={data?.charts.scanner_performance ?? []} />}
        </Grid>
        <Grid item xs={12} md={6}>
          <Box sx={{ bgcolor: 'background.paper', border: '1px solid', borderColor: 'divider', borderRadius: 2, p: 2 }}>
            <Typography variant="h6" fontWeight={700} mb={2}>Recent Scans</Typography>
            {isLoading ? <Skeleton height={200} /> : (
              <Box display="flex" flexDirection="column" gap={1}>
                {(data?.recent_activity ?? []).slice(0, 6).map(scan => (
                  <Box key={scan.id} display="flex" justifyContent="space-between" alignItems="center"
                    sx={{ p: 1.5, borderRadius: 1.5, bgcolor: 'action.hover' }}>
                    <Box>
                      <Typography fontSize="0.85rem" fontWeight={600}>{scan.scan_type.replace('_', ' ').toUpperCase()}</Typography>
                      <Typography fontSize="0.75rem" color="text.secondary">
                        C:{scan.findings_summary.critical ?? 0} H:{scan.findings_summary.high ?? 0} M:{scan.findings_summary.medium ?? 0}
                      </Typography>
                    </Box>
                    <StatusBadge status={scan.status as ScanStatus} />
                  </Box>
                ))}
              </Box>
            )}
          </Box>
        </Grid>
      </Grid>
    </Box>
  );
};
