import React, { useState } from 'react';
import {
  Box, Typography, Stepper, Step, StepLabel, Card, CardContent,
  Button, Grid, Checkbox, FormControlLabel, Chip, MenuItem, Select,
  FormControl, InputLabel, TextField, Alert, LinearProgress,
} from '@mui/material';
import RadarIcon from '@mui/icons-material/Radar';
import { useQuery, useMutation } from '@tanstack/react-query';
import { assetsApi, scansApi } from '../api/queries';
import { useNavigate, useSearchParams } from 'react-router-dom';
import toast from 'react-hot-toast';

const SCAN_TYPES = [
  { value: 'passive_web', label: 'Passive Web Scan', desc: 'Non-intrusive web analysis', color: '#10b981' },
  { value: 'active_web', label: 'Active Web Scan', desc: 'Full web vulnerability scan', color: '#ef4444' },
  { value: 'network_vuln', label: 'Network Vulnerability', desc: 'Network & service vulns', color: '#8b5cf6' },
  { value: 'ssl_scan', label: 'SSL/TLS Scan', desc: 'Certificate & cipher analysis', color: '#0ea5e9' },
  { value: 'port_scan', label: 'Port Scan', desc: 'Open ports & services', color: '#f59e0b' },
  { value: 'api_scan', label: 'API Security Scan', desc: 'REST/GraphQL API testing', color: '#ec4899' },
  { value: 'subdomain_enum', label: 'Subdomain Enumeration', desc: 'Discover subdomains', color: '#6366f1' },
  { value: 'dns_enum', label: 'DNS Enumeration', desc: 'DNS records & zones', color: '#14b8a6' },
  { value: 'tech_detection', label: 'Technology Detection', desc: 'Fingerprint tech stack', color: '#64748b' },
];

const SCANNERS = [
  { value: 'owasp_zap', label: 'OWASP ZAP', category: 'Web' },
  { value: 'nmap', label: 'Nmap', category: 'Network' },
  { value: 'nuclei', label: 'Nuclei', category: 'CVE / Templates' },
  { value: 'openvas', label: 'OpenVAS', category: 'Vulnerability' },
  { value: 'sslyze', label: 'SSLyze', category: 'SSL/TLS' },
  { value: 'whatweb', label: 'WhatWeb', category: 'Tech Detection' },
  { value: 'subfinder', label: 'Subfinder', category: 'Recon' },
  { value: 'assetfinder', label: 'Assetfinder', category: 'Recon' },
  { value: 'httpx', label: 'httpx', category: 'Probing' },
  { value: 'dnsx', label: 'dnsx', category: 'DNS' },
  { value: 'naabu', label: 'Naabu', category: 'Ports' },
  { value: 'nikto', label: 'Nikto', category: 'Web' },
  { value: 'gobuster', label: 'Gobuster', category: 'Discovery' },
];

const STEPS = ['Select Target', 'Scan Type', 'Configure Scanners', 'Schedule & Launch'];

export const NewScanPage: React.FC = () => {
  const nav = useNavigate();
  const [sp] = useSearchParams();
  const [step, setStep] = useState(0);
  const [assetId, setAssetId] = useState(sp.get('asset_id') ?? '');
  const [scanType, setScanType] = useState('');
  const [scanners, setScanners] = useState<string[]>([]);
  const [schedule, setSchedule] = useState('once');

  const { data: assets = [] } = useQuery({ queryKey: ['assets'], queryFn: () => assetsApi.list() });

  const createMut = useMutation({
    mutationFn: () => scansApi.create({ asset_id: assetId, scan_type: scanType, scanners, schedule_frequency: schedule }),
    onSuccess: (data) => { toast.success('Scan launched!'); nav(`/scans/${data.id}`); },
    onError: () => toast.error('Failed to create scan'),
  });

  const toggleScanner = (v: string) =>
    setScanners(p => p.includes(v) ? p.filter(s => s !== v) : [...p, v]);

  const canProceed = [
    !!assetId, !!scanType, scanners.length > 0, true,
  ][step];

  return (
    <Box maxWidth={900} mx="auto">
      <Box display="flex" alignItems="center" gap={1.5} mb={3}>
        <RadarIcon color="primary" sx={{ fontSize: 28 }} />
        <Box>
          <Typography variant="h4" fontWeight={800}>New Scan</Typography>
          <Typography color="text.secondary">Configure and launch a security assessment</Typography>
        </Box>
      </Box>

      <Stepper activeStep={step} sx={{ mb: 4 }}>
        {STEPS.map(s => <Step key={s}><StepLabel>{s}</StepLabel></Step>)}
      </Stepper>

      <Card>
        <CardContent sx={{ p: 3 }}>
          {/* Step 0: Select Target */}
          {step === 0 && (
            <Box>
              <Typography variant="h6" fontWeight={700} mb={2}>Select Target Asset</Typography>
              <Grid container spacing={2}>
                {assets.map((a: any) => (
                  <Grid item xs={12} sm={6} key={a.id}>
                    <Card variant="outlined" onClick={() => setAssetId(a.id)} sx={{
                      cursor: 'pointer', transition: 'all 0.15s',
                      border: assetId === a.id ? '2px solid' : '1px solid',
                      borderColor: assetId === a.id ? 'primary.main' : 'divider',
                      bgcolor: assetId === a.id ? 'primary.main' + '11' : 'transparent',
                    }}>
                      <CardContent sx={{ py: 1.5 }}>
                        <Typography fontWeight={600}>{a.name}</Typography>
                        <Typography variant="caption" color="text.secondary">{a.value}</Typography>
                        <Box mt={0.5}><Chip label={a.type.replace('_',' ')} size="small" /></Box>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>
          )}

          {/* Step 1: Scan Type */}
          {step === 1 && (
            <Box>
              <Typography variant="h6" fontWeight={700} mb={2}>Choose Scan Type</Typography>
              <Grid container spacing={2}>
                {SCAN_TYPES.map(st => (
                  <Grid item xs={12} sm={6} md={4} key={st.value}>
                    <Card variant="outlined" onClick={() => { setScanType(st.value); setScanners([]); }} sx={{
                      cursor: 'pointer', transition: 'all 0.15s',
                      border: scanType === st.value ? `2px solid ${st.color}` : '1px solid',
                      borderColor: scanType === st.value ? st.color : 'divider',
                      bgcolor: scanType === st.value ? st.color + '11' : 'transparent',
                    }}>
                      <CardContent sx={{ py: 1.5 }}>
                        <Box sx={{ width: 8, height: 8, borderRadius: '50%', bgcolor: st.color, mb: 0.5 }} />
                        <Typography fontWeight={700} fontSize="0.9rem">{st.label}</Typography>
                        <Typography variant="caption" color="text.secondary">{st.desc}</Typography>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>
          )}

          {/* Step 2: Scanner Selection */}
          {step === 2 && (
            <Box>
              <Typography variant="h6" fontWeight={700} mb={0.5}>Select Scanners</Typography>
              <Typography color="text.secondary" mb={2}>Choose which security tools to include in this scan</Typography>
              <Grid container spacing={1.5}>
                {SCANNERS.map(sc => (
                  <Grid item xs={12} sm={6} md={4} key={sc.value}>
                    <Card variant="outlined" onClick={() => toggleScanner(sc.value)} sx={{
                      cursor: 'pointer', transition: 'all 0.15s',
                      border: scanners.includes(sc.value) ? '2px solid' : '1px solid',
                      borderColor: scanners.includes(sc.value) ? 'primary.main' : 'divider',
                      bgcolor: scanners.includes(sc.value) ? 'primary.main' + '11' : 'transparent',
                    }}>
                      <CardContent sx={{ py: 1.2, display: 'flex', alignItems: 'center', gap: 1.5 }}>
                        <Checkbox checked={scanners.includes(sc.value)} size="small" />
                        <Box>
                          <Typography fontWeight={600} fontSize="0.875rem">{sc.label}</Typography>
                          <Chip label={sc.category} size="small" sx={{ fontSize: '0.65rem', height: 18 }} />
                        </Box>
                      </CardContent>
                    </Card>
                  </Grid>
                ))}
              </Grid>
            </Box>
          )}

          {/* Step 3: Schedule */}
          {step === 3 && (
            <Box maxWidth={480}>
              <Typography variant="h6" fontWeight={700} mb={2}>Schedule & Review</Typography>
              <FormControl fullWidth sx={{ mb: 3 }}>
                <InputLabel>Schedule</InputLabel>
                <Select value={schedule} label="Schedule" onChange={e => setSchedule(e.target.value)}>
                  <MenuItem value="once">Run Once (Immediately)</MenuItem>
                  <MenuItem value="daily">Daily</MenuItem>
                  <MenuItem value="weekly">Weekly</MenuItem>
                  <MenuItem value="monthly">Monthly</MenuItem>
                </Select>
              </FormControl>
              <Alert severity="info" sx={{ mb: 2 }}>
                <Typography variant="body2">
                  <strong>Target:</strong> {assets.find((a: any) => a.id === assetId)?.name}<br />
                  <strong>Scan Type:</strong> {scanType.replace('_', ' ')}<br />
                  <strong>Scanners:</strong> {scanners.join(', ')}<br />
                  <strong>Schedule:</strong> {schedule}
                </Typography>
              </Alert>
            </Box>
          )}
        </CardContent>
      </Card>

      {/* Navigation */}
      <Box display="flex" justifyContent="space-between" mt={3}>
        <Button disabled={step === 0} onClick={() => setStep(s => s - 1)} variant="outlined">Back</Button>
        {step < 3 ? (
          <Button variant="contained" disabled={!canProceed} onClick={() => setStep(s => s + 1)}>
            Continue
          </Button>
        ) : (
          <Button variant="contained" color="success" disabled={createMut.isPending}
            startIcon={<RadarIcon />} onClick={() => createMut.mutate()}>
            {createMut.isPending ? 'Launching…' : 'Launch Scan'}
          </Button>
        )}
      </Box>
    </Box>
  );
};
