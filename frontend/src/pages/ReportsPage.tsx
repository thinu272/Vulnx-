import React from 'react';
import {
  Box, Typography, Card, CardContent, Table, TableHead, TableRow, TableCell,
  TableBody, Chip, Button, IconButton, Tooltip,
} from '@mui/material';
import AssessmentIcon from '@mui/icons-material/Assessment';
import DownloadIcon from '@mui/icons-material/Download';
import { useQuery } from '@tanstack/react-query';
import { reportsApi } from '../api/queries';
import toast from 'react-hot-toast';

const FORMAT_COLORS: Record<string, string> = { pdf: '#ef4444', xlsx: '#10b981', csv: '#0ea5e9', json: '#f59e0b' };

export const ReportsPage: React.FC = () => {
  const { data: reports = [], isLoading } = useQuery({ queryKey: ['reports'], queryFn: reportsApi.list });

  const handleDownload = async (id: string) => {
    try {
      const url = await reportsApi.download(id);
      window.open(url, '_blank');
    } catch { toast.error('Failed to fetch download link'); }
  };

  return (
    <Box>
      <Box display="flex" alignItems="center" gap={1.5} mb={3}>
        <AssessmentIcon color="primary" sx={{ fontSize: 28 }} />
        <Box>
          <Typography variant="h4" fontWeight={800}>Reports</Typography>
          <Typography color="text.secondary">Generated PDF, Excel, CSV, and JSON exports</Typography>
        </Box>
      </Box>

      <Card>
        <CardContent>
          <Table>
            <TableHead>
              <TableRow sx={{ '& th': { fontWeight: 700, color: 'text.secondary', fontSize: '0.75rem', textTransform: 'uppercase' } }}>
                <TableCell>Scan ID</TableCell>
                <TableCell>Format</TableCell>
                <TableCell>Generated</TableCell>
                <TableCell align="right">Download</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(reports as any[]).map(r => (
                <TableRow key={r.id} hover>
                  <TableCell><Typography fontSize="0.85rem" fontFamily="monospace">{r.scan_id.slice(0, 12)}…</Typography></TableCell>
                  <TableCell>
                    <Chip label={r.format.toUpperCase()} size="small"
                      sx={{ bgcolor: FORMAT_COLORS[r.format] + '22', color: FORMAT_COLORS[r.format], fontWeight: 700 }} />
                  </TableCell>
                  <TableCell><Typography fontSize="0.8rem" color="text.secondary">{new Date(r.created_at).toLocaleString()}</Typography></TableCell>
                  <TableCell align="right">
                    <Tooltip title="Download">
                      <IconButton size="small" onClick={() => handleDownload(r.id)}><DownloadIcon fontSize="small" /></IconButton>
                    </Tooltip>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
          {reports.length === 0 && !isLoading && (
            <Box textAlign="center" py={6}>
              <Typography color="text.secondary">No reports generated yet. Generate one from a completed scan's detail page.</Typography>
            </Box>
          )}
        </CardContent>
      </Card>
    </Box>
  );
};
