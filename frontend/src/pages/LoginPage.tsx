import React, { useState } from 'react';
import { Box, Card, CardContent, Typography, TextField, Button, Tab, Tabs, InputAdornment, IconButton, Alert } from '@mui/material';
import ShieldIcon from '@mui/icons-material/Shield';
import Visibility from '@mui/icons-material/Visibility';
import VisibilityOff from '@mui/icons-material/VisibilityOff';
import { useNavigate } from 'react-router-dom';
import { useAppDispatch } from '../hooks/useAppDispatch';
import { setCredentials } from '../store/authSlice';
import { authApi } from '../api/queries';
import toast from 'react-hot-toast';

export const LoginPage: React.FC = () => {
  const [tab, setTab] = useState(0);
  const [showPwd, setShowPwd] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [form, setForm] = useState({ email: '', password: '', full_name: '', org_name: '' });
  const dispatch = useAppDispatch();
  const nav = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(''); setLoading(true);
    try {
      let tokens;
      if (tab === 0) {
        tokens = await authApi.login({ email: form.email, password: form.password });
      } else {
        tokens = await authApi.register({ email: form.email, password: form.password, full_name: form.full_name, org_name: form.org_name });
      }
      localStorage.setItem('access_token', tokens.access_token);
      localStorage.setItem('refresh_token', tokens.refresh_token);
      const user = await authApi.me();
      dispatch(setCredentials({ user, ...tokens }));
      toast.success('Welcome to VulnX!');
      nav('/dashboard');
    } catch (err: any) {
      setError(err.response?.data?.detail ?? 'Authentication failed');
    } finally { setLoading(false); }
  };

  const F = (key: keyof typeof form) => ({
    value: form[key], onChange: (e: React.ChangeEvent<HTMLInputElement>) => setForm(p => ({ ...p, [key]: e.target.value }))
  });

  return (
    <Box minHeight="100vh" display="flex" alignItems="center" justifyContent="center"
      sx={{ bgcolor: 'background.default', backgroundImage: 'radial-gradient(ellipse at top, #0ea5e920 0%, transparent 70%)' }}>
      <Card sx={{ width: '100%', maxWidth: 440 }}>
        <CardContent sx={{ p: 4 }}>
          <Box display="flex" alignItems="center" gap={1.5} mb={3}>
            <Box sx={{ p: 1, bgcolor: 'primary.main', borderRadius: 1.5, display: 'flex' }}>
              <ShieldIcon sx={{ color: '#fff', fontSize: 28 }} />
            </Box>
            <Box>
              <Typography variant="h5" fontWeight={800}>VulnX</Typography>
              <Typography variant="caption" color="text.secondary">Enterprise Security Platform</Typography>
            </Box>
          </Box>

          <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ mb: 3 }}>
            <Tab label="Sign In" />
            <Tab label="Create Account" />
          </Tabs>

          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

          <Box component="form" onSubmit={handleSubmit} display="flex" flexDirection="column" gap={2}>
            {tab === 1 && <>
              <TextField label="Organization Name" required {...F('org_name')} />
              <TextField label="Full Name" required {...F('full_name')} />
            </>}
            <TextField label="Email Address" type="email" required {...F('email')} />
            <TextField label="Password" type={showPwd ? 'text' : 'password'} required {...F('password')}
              InputProps={{ endAdornment: (
                <InputAdornment position="end">
                  <IconButton onClick={() => setShowPwd(p => !p)} edge="end">
                    {showPwd ? <VisibilityOff /> : <Visibility />}
                  </IconButton>
                </InputAdornment>
              )}} />
            <Button type="submit" variant="contained" size="large" disabled={loading} sx={{ mt: 1 }}>
              {loading ? 'Please wait…' : tab === 0 ? 'Sign In' : 'Create Account'}
            </Button>
          </Box>
        </CardContent>
      </Card>
    </Box>
  );
};
