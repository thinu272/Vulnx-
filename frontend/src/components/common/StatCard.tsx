import React from 'react';
import { Card, CardContent, Typography, Box, Skeleton } from '@mui/material';

interface Props {
  title: string; value: number | string; icon: React.ReactNode;
  color?: string; subtitle?: string; loading?: boolean;
}
export const StatCard: React.FC<Props> = ({ title, value, icon, color = '#0ea5e9', subtitle, loading }) => (
  <Card sx={{ height: '100%', position: 'relative', overflow: 'hidden' }}>
    <Box sx={{ position: 'absolute', top: 0, left: 0, right: 0, height: 3, bgcolor: color }} />
    <CardContent sx={{ pt: 2.5 }}>
      <Box display="flex" justifyContent="space-between" alignItems="flex-start">
        <Box>
          <Typography variant="caption" color="text.secondary" fontWeight={600} letterSpacing="0.08em" sx={{ textTransform: 'uppercase' }}>
            {title}
          </Typography>
          {loading ? <Skeleton width={80} height={40} /> :
            <Typography variant="h3" fontWeight={800} sx={{ color, lineHeight: 1.2, mt: 0.5 }}>
              {typeof value === 'number' ? value.toLocaleString() : value}
            </Typography>}
          {subtitle && <Typography variant="caption" color="text.secondary">{subtitle}</Typography>}
        </Box>
        <Box sx={{ p: 1.5, borderRadius: 2, bgcolor: color + '22', color, display: 'flex' }}>{icon}</Box>
      </Box>
    </CardContent>
  </Card>
);
