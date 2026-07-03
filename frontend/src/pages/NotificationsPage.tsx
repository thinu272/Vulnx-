import React, { useState } from 'react';
import {
  Box, Typography, Card, CardContent, Grid, Button, Dialog, DialogTitle,
  DialogContent, DialogActions, TextField, MenuItem, Select, FormControl,
  InputLabel, Checkbox, FormGroup, FormControlLabel, IconButton, Chip,
} from '@mui/material';
import AddIcon from '@mui/icons-material/Add';
import DeleteIcon from '@mui/icons-material/Delete';
import ScienceIcon from '@mui/icons-material/Science';
import EmailIcon from '@mui/icons-material/Email';
import TagIcon from '@mui/icons-material/Tag';
import WebhookIcon from '@mui/icons-material/Webhook';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { notificationsApi } from '../api/queries';
import toast from 'react-hot-toast';

const TYPE_ICONS: Record<string, React.ReactNode> = {
  email: <EmailIcon />, slack: <TagIcon />, discord: <TagIcon />, webhook: <WebhookIcon />,
};
const EVENTS = ['scan_started', 'scan_completed', 'critical_vulnerability_found', 'report_generated'];

export const NotificationsPage: React.FC = () => {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({ type: 'slack', name: '', configValue: '', events: [] as string[] });

  const { data: channels = [] } = useQuery({ queryKey: ['channels'], queryFn: notificationsApi.list });

  const createMut = useMutation({
    mutationFn: () => {
      const config = form.type === 'email' ? { emails: form.configValue.split(',').map(s => s.trim()) }
        : form.type === 'webhook' ? { url: form.configValue }
        : { webhook_url: form.configValue };
      return notificationsApi.create({ type: form.type, name: form.name, config, events: form.events });
    },
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['channels'] }); setOpen(false); toast.success('Channel added'); },
  });

  const deleteMut = useMutation({
    mutationFn: (id: string) => notificationsApi.delete(id),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ['channels'] }); },
  });

  const testMut = useMutation({
    mutationFn: (id: string) => notificationsApi.test(id),
    onSuccess: (r) => toast[r.ok ? 'success' : 'error'](r.ok ? 'Test sent successfully!' : (r.detail ?? 'Test failed')),
  });

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" fontWeight={800}>Notifications</Typography>
          <Typography color="text.secondary">Email, Slack, Discord, and Webhook alerting</Typography>
        </Box>
        <Button variant="contained" startIcon={<AddIcon />} onClick={() => setOpen(true)}>Add Channel</Button>
      </Box>

      <Grid container spacing={2}>
        {(channels as any[]).map(ch => (
          <Grid item xs={12} sm={6} md={4} key={ch.id}>
            <Card>
              <CardContent>
                <Box display="flex" justifyContent="space-between" alignItems="flex-start">
                  <Box display="flex" gap={1.5} alignItems="center">
                    <Box sx={{ p: 1, bgcolor: 'primary.main22', color: 'primary.main', borderRadius: 1.5 }}>
                      {TYPE_ICONS[ch.type]}
                    </Box>
                    <Box>
                      <Typography fontWeight={700}>{ch.name}</Typography>
                      <Chip label={ch.type} size="small" sx={{ fontSize: '0.65rem' }} />
                    </Box>
                  </Box>
                  <IconButton size="small" color="error" onClick={() => deleteMut.mutate(ch.id)}>
                    <DeleteIcon fontSize="small" />
                  </IconButton>
                </Box>
                <Box mt={1.5} display="flex" flexWrap="wrap" gap={0.5}>
                  {ch.events.map((e: string) => <Chip key={e} label={e.replace(/_/g, ' ')} size="small" variant="outlined" sx={{ fontSize: '0.65rem' }} />)}
                </Box>
                <Button size="small" startIcon={<ScienceIcon />} sx={{ mt: 1.5 }} onClick={() => testMut.mutate(ch.id)}>
                  Send Test
                </Button>
              </CardContent>
            </Card>
          </Grid>
        ))}
        {channels.length === 0 && (
          <Grid item xs={12}>
            <Typography color="text.secondary" textAlign="center" py={6}>No notification channels configured yet.</Typography>
          </Grid>
        )}
      </Grid>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle fontWeight={700}>Add Notification Channel</DialogTitle>
        <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
          <FormControl>
            <InputLabel>Channel Type</InputLabel>
            <Select value={form.type} label="Channel Type" onChange={e => setForm(p => ({ ...p, type: e.target.value }))}>
              <MenuItem value="slack">Slack</MenuItem>
              <MenuItem value="discord">Discord</MenuItem>
              <MenuItem value="webhook">Generic Webhook</MenuItem>
              <MenuItem value="email">Email</MenuItem>
            </Select>
          </FormControl>
          <TextField label="Channel Name" value={form.name} onChange={e => setForm(p => ({ ...p, name: e.target.value }))} />
          <TextField label={form.type === 'email' ? 'Email addresses (comma-separated)' : form.type === 'webhook' ? 'Webhook URL' : 'Webhook URL'}
            value={form.configValue} onChange={e => setForm(p => ({ ...p, configValue: e.target.value }))} />
          <FormGroup>
            <Typography variant="caption" color="text.secondary" mb={0.5}>Trigger Events</Typography>
            {EVENTS.map(ev => (
              <FormControlLabel key={ev} control={<Checkbox checked={form.events.includes(ev)}
                onChange={() => setForm(p => ({ ...p, events: p.events.includes(ev) ? p.events.filter(e => e !== ev) : [...p.events, ev] }))} />}
                label={ev.replace(/_/g, ' ')} />
            ))}
          </FormGroup>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setOpen(false)}>Cancel</Button>
          <Button variant="contained" onClick={() => createMut.mutate()} disabled={!form.name || !form.configValue}>Add Channel</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};
