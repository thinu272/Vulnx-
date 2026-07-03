import React, { useState } from 'react';
import {
  Box, Typography, Button, Card, CardContent, Grid, Chip, TextField,
  Dialog, DialogTitle, DialogContent, DialogActions, MenuItem, Select,
  FormControl, InputLabel, IconButton, Tooltip, LinearProgress,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import RadarIcon from '@mui/icons-material/Radar';
import LanguageIcon from '@mui/icons-material/Language';
import DnsIcon from '@mui/icons-material/Dns';
import RouterIcon from '@mui/icons-material/Router';
import CloudIcon from '@mui/icons-material/Cloud';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { assetsApi } from '../api/queries';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';
import type { AssetType, Asset } from '../types';

const TYPE_ICONS: Record<AssetType, React.ReactNode> = {
  website: <LanguageIcon />, domain: <DnsIcon />, ip_address: <RouterIcon />,
  cidr: <RouterIcon />, cloud_asset: <CloudIcon />, api_endpoint: <LanguageIcon />,
};
const TYPE_COLORS: Record<AssetType, string> = {
  website: '#0ea5e9', domain: '#6366f1', ip_address: '#10b981',
  cidr: '#f59e0b', cloud_asset: '#8b5cf6', api_endpoint: '#ec4899',
};

const RISK_COLOR = (score: number) =>
  score >= 50 ? '#b91c1c' : score >= 25 ? '#d97706' : score >= 5 ? '#2563eb' : '#10b981';

export const AssetsPage: React.FC = () => {
  const qc = useQueryClient();
  const nav = useNavigate();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ name: '', type: 'website' as AssetType, value: '', owner: '', tags: '' });

  const { data: assets = [], isLoading } = useQuery({ queryKey: ['assets'], queryFn: () => assetsApi.list() });

  const createMut = useMutation({
    mutationFn: () => assetsApi.create({ ...form, tags: form.tags.split(',').map(t => t.trim()).filter(Boolean) }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['assets'] }); setOpen(false); toast.success('Asset created'); },
    onError: () => toast.error('Failed to create asset'),
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) => assetsApi.delete(id),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['assets'] }); toast.success('Asset removed'); },
  });

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" fontWeight={800}>Assets</Typography>
          <Typography color="text.secondary">Manage your attack surface — websites, domains, IPs, networks</Typography>
        </Box>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => setOpen(true)}>Add Asset</Button>
      </Box>

      {isLoading && <LinearProgress sx={{ mb: 2, borderRadius: 1 }} />}

      <Grid container spacing={2}>
        {assets.map((asset: Asset) => {
          const riskScore = asset.risk_score;
          const typeColor = TYPE_COLORS[asset.type];
          return (
            <Grid item xs={12} sm={6} lg={4} key={asset.id}>
              <Card sx={{ cursor: 'pointer', transition: 'all 0.2s', '&:hover': { transform: 'translateY(-2px)', boxShadow: 6 } }}>
                <Box sx={{ height: 3, bgcolor: typeColor }} />
                <CardContent>
                  <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                    <Box display="flex" gap={1.5} alignItems="center">
                      <Box sx={{ p: 1, bgcolor: typeColor + '22', color: typeColor, borderRadius: 1.5, display: 'flex' }}>
                        {TYPE_ICONS[asset.type]}
                      </Box>
                      <Box>
                        <Typography fontWeight={700} fontSize="0.95rem">{asset.name}</Typography>
                        <Typography fontSize="0.78rem" color="text.secondary">{asset.value}</Typography>
                      </Box>
                    </Box>
                    <Box display="flex" gap={0.5}>
                      <Tooltip title="Start Scan">
                        <IconButton size="small" onClick={() => nav(`/scans/new?asset_id=${asset.id}`)}>
                          <RadarIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                      <Tooltip title="Remove asset">
                        <IconButton size="small" color="error" onClick={() => deleteMut.mutate(asset.id)}>
                          <DeleteIcon fontSize="small" />
                        </IconButton>
                      </Tooltip>
                    </Box>
                  </Box>

                  <Box mt={2}>
                    <Box display="flex" justifyContent="space-between" mb={0.5}>
                      <Typography variant="caption" color="text.secondary">Risk Score</Typography>
                      <Typography variant="caption" fontWeight={700} sx={{ color: RISK_COLOR(riskScore) }}>
                        {riskScore.toFixed(1)}
                      </Typography>
                    </Box>
                    <LinearProgress variant="determinate" value={Math.min(riskScore, 100)}
                      sx={{ borderRadius: 1, bgcolor: '#1f2937',
                        '& .MuiLinearProgress-bar': { bgcolor: RISK_COLOR(riskScore), borderRadius: 1 } }} />
                  </Box>

                  <Box mt={1.5} display="flex" flexWrap="wrap" gap={0.5}>
                    <Chip label={asset.type.replace('_', ' ')} size="small" sx={{ bgcolor: typeColor + '22', color: typeColor, fontSize: '0.7rem' }} />
                    {asset.tags.map(t => <Chip key={t} label={t} size="small" variant="outlined" sx={{ fontSize: '0.7rem' }} />)}
                  </Box>

                  {asset.last_scan_at && (
                    <Typography variant="caption" color="text.secondary" sx={{ mt: 1, display: 'block' }}>
                      Last scanned: {new Date(asset.last_scan_at).toLocaleDateString()}
                    </Typography>
                  )}
                </CardContent>
              </Card>
            </Grid>
          );
        })}

        {assets.length === 0 && !isLoading && (
          <Grid item xs={12}>
            <Box textAlign="center" py={8}>
              <Typography variant="h6" color="text.secondary" mb={1}>No assets yet</Typography>
              <Typography color="text.secondary" mb={3}>Add your first asset to start scanning</Typography>
              <Button variant="contained" startIcon={<AddIcon />} onClick={() => setOpen(true)}>Add Asset</Button>
            </Box>
          </Grid>
        )}
      </Grid>

      {/* Create Asset Dialog */}
      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle fontWeight={700}>Add New Asset</DialogTitle>
        <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
          <TextField label="Asset Name" value={form.name} onChange={e => setForm(p => ({ ...p, name: e.target.value }))} required />
          <FormControl>
            <InputLabel>Asset Type</InputLabel>
            <Select value={form.type} label="Asset Type" onChange={e => setForm(p => ({ ...p, type: e.target.value as AssetType }))}>
              {(['website','domain','ip_address','cidr','cloud_asset','api_endpoint'] as AssetType[]).map(t =>
                <MenuItem key={t} value={t}>{t.replace('_', ' ')}</MenuItem>)}
            </Select>
          </FormControl>
          <TextField label="Value (URL / IP / CIDR / Domain)" value={form.value}
            onChange={e => setForm(p => ({ ...p, value: e.target.value }))} required
            helperText="e.g. https://example.com, 192.168.1.0/24, example.com" />
          <TextField label="Owner" value={form.owner} onChange={e => setForm(p => ({ ...p, owner: e.target.value }))} />
          <TextField label="Tags (comma-separated)" value={form.tags} onChange={e => setForm(p => ({ ...p, tags: e.target.value }))} />
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button variant="contained" onClick={() => createMut.mutate()} disabled={createMut.isPending || !form.name || !form.value}>
            {createMut.isPending ? 'Creating…' : 'Create Asset'}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};
