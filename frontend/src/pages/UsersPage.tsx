import React, { useState } from 'react';
import {
  Box, Typography, Table, TableHead, TableRow, TableCell, TableBody, Card,
  CardContent, Chip, Button, Dialog, DialogTitle, DialogContent, DialogActions,
  TextField, Select, MenuItem, FormControl, InputLabel, IconButton, Alert,
} from '@mui/material';
import PersonAddIcon from '@mui/icons-material/PersonAdd';
import DeleteIcon from '@mui/icons-material/Delete';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../api/client';
import toast from 'react-hot-toast';

const ROLE_COLORS: Record<string, string> = { admin: '#b91c1c', security_analyst: '#0ea5e9', auditor: '#f59e0b', viewer: '#64748b' };

export const UsersPage: React.FC = () => {
  const qc = useQueryClient();
  const [open, setOpen] = useState(false);
  const [tempPwd, setTempPwd] = useState('');
  const [form, setForm] = useState({ email: '', full_name: '', role: 'viewer' });

  const { data: users = [] } = useQuery({ queryKey: ['users'], queryFn: () => api.get('/users').then(r => r.data) });

  const inviteMut = useMutation({
    mutationFn: () => api.post('/users/invite', form).then(r => r.data),
    onSuccess: (d) => { qc.invalidateQueries({ queryKey: ['users'] }); setTempPwd(d.temp_password); toast.success('User invited'); },
  });

  const roleMut = useMutation({
    mutationFn: ({ id, role }: { id: string; role: string }) => api.patch(`/users/${id}/role`, { role }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  });

  const deactivateMut = useMutation({
    mutationFn: (id: string) => api.delete(`/users/${id}`),
    onSuccess: () => qc.invalidateQueries({ queryKey: ['users'] }),
  });

  return (
    <Box>
      <Box display="flex" justifyContent="space-between" alignItems="center" mb={3}>
        <Box>
          <Typography variant="h4" fontWeight={800}>Team</Typography>
          <Typography color="text.secondary">Manage organization members and roles (RBAC)</Typography>
        </Box>
        <Button variant="contained" startIcon={<PersonAddIcon />} onClick={() => { setTempPwd(''); setOpen(true); }}>Invite User</Button>
      </Box>

      <Card>
        <CardContent>
          <Table>
            <TableHead>
              <TableRow sx={{ '& th': { fontWeight: 700, color: 'text.secondary', fontSize: '0.75rem', textTransform: 'uppercase' } }}>
                <TableCell>Name</TableCell><TableCell>Email</TableCell><TableCell>Role</TableCell>
                <TableCell>Status</TableCell><TableCell>Last Login</TableCell><TableCell align="right">Actions</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {(users as any[]).map(u => (
                <TableRow key={u.id} hover>
                  <TableCell>{u.full_name}</TableCell>
                  <TableCell><Typography fontSize="0.85rem" color="text.secondary">{u.email}</Typography></TableCell>
                  <TableCell>
                    <FormControl size="small" sx={{ minWidth: 160 }}>
                      <Select value={u.role} onChange={e => roleMut.mutate({ id: u.id, role: e.target.value })}
                        sx={{ fontSize: '0.8rem' }}>
                        {['admin','security_analyst','auditor','viewer'].map(r => <MenuItem key={r} value={r}>{r.replace('_',' ')}</MenuItem>)}
                      </Select>
                    </FormControl>
                  </TableCell>
                  <TableCell>
                    <Chip label={u.is_active ? 'Active' : 'Disabled'} size="small"
                      color={u.is_active ? 'success' : 'default'} />
                  </TableCell>
                  <TableCell><Typography fontSize="0.8rem" color="text.secondary">{u.last_login ? new Date(u.last_login).toLocaleString() : 'Never'}</Typography></TableCell>
                  <TableCell align="right">
                    <IconButton size="small" color="error" onClick={() => deactivateMut.mutate(u.id)}><DeleteIcon fontSize="small" /></IconButton>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </CardContent>
      </Card>

      <Dialog open={open} onClose={() => setOpen(false)} maxWidth="sm" fullWidth>
        <DialogTitle fontWeight={700}>Invite Team Member</DialogTitle>
        <DialogContent sx={{ display: 'flex', flexDirection: 'column', gap: 2, pt: 2 }}>
          {tempPwd && <Alert severity="success">Temporary password: <strong>{tempPwd}</strong> — share securely, user should change it on first login.</Alert>}
          <TextField label="Full Name" value={form.full_name} onChange={e => setForm(p => ({ ...p, full_name: e.target.value }))} />
          <TextField label="Email" type="email" value={form.email} onChange={e => setForm(p => ({ ...p, email: e.target.value }))} />
          <FormControl>
            <InputLabel>Role</InputLabel>
            <Select value={form.role} label="Role" onChange={e => setForm(p => ({ ...p, role: e.target.value }))}>
              {['admin','security_analyst','auditor','viewer'].map(r => <MenuItem key={r} value={r}>{r.replace('_',' ')}</MenuItem>)}
            </Select>
          </FormControl>
        </DialogContent>
        <DialogActions sx={{ px: 3, pb: 2 }}>
          <Button onClick={() => setOpen(false)}>Close</Button>
          <Button variant="contained" onClick={() => inviteMut.mutate()} disabled={!form.email || !form.full_name}>Invite</Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
};
