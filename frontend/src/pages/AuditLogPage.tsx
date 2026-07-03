import React from 'react';
import { Box, Typography, Card, CardContent, Table, TableHead, TableRow, TableCell, TableBody, Chip } from '@mui/material';
import HistoryIcon from '@mui/icons-material/History';
import { useQuery } from '@tanstack/react-query';
import { api } from '../api/client';

export const AuditLogPage: React.FC = () => {
  const { data: logs = [] } = useQuery({ queryKey: ['audit'], queryFn: () => api.get('/audit').then(r => r.data) });

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1.5} mb={3}>
        <HistoryIcon color="primary" sx={{ fontSize: 28 }} />
        <Box>
          <Typography variant="h4" fontWeight={800}>Audit Log</Typography>
          <Typography color="text.secondary">Tamper-evident trail of all sensitive platform actions</Typography>
        </Box>
      </Box>
      <Card>
        <CardContent>
          <Table size="small">
            <TableHead>
              <TableRow sx={{ '& th': { fontWeight: 700, color: 'text.secondary', fontSize: '0.75rem', textTransform: 'uppercase' } }}>
                <TableCell>Action</TableCell><TableCell>Resource</TableCell><TableCell>User</TableCell>
                <TableCell>IP</TableCell><TableCell>Time</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(logs as any[]).map(l => (
                <TableRow key={l.id} hover>
                  <TableCell><Chip label={l.action} size="small" sx={{ fontSize: '0.7rem' }} /></TableCell>
                  <TableCell><Typography fontSize="0.8rem">{l.resource_type} {l.resource_id?.slice(0,8)}</Typography></TableCell>
                  <TableCell><Typography fontSize="0.8rem" color="text.secondary">{l.user_id?.slice(0,8) ?? 'system'}</Typography></TableCell>
                  <TableCell><Typography fontSize="0.8rem" color="text.secondary">{l.ip_address ?? '—'}</Typography></TableCell>
                  <TableCell><Typography fontSize="0.75rem" color="text.secondary">{new Date(l.created_at).toLocaleString()}</Typography></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>
    </Box>
  );
};
