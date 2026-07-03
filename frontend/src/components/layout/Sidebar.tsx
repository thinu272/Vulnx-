import React from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  Box, List, ListItemButton, ListItemIcon, ListItemText, Typography,
  Avatar, Tooltip, Divider,
} from '@mui/material';
import DashboardIcon from '@mui/icons-material/Dashboard';
import DeviceHubIcon from '@mui/icons-material/DeviceHub';
import RadarIcon from '@mui/icons-material/Radar';
import BugReportIcon from '@mui/icons-material/BugReport';
import AssessmentIcon from '@mui/icons-material/Assessment';
import NotificationsIcon from '@mui/icons-material/Notifications';
import PeopleIcon from '@mui/icons-material/People';
import HistoryIcon from '@mui/icons-material/History';
import ShieldIcon from '@mui/icons-material/Shield';
import { useAppSelector } from '../../hooks/useAppDispatch';

const NAV = [
  { path: '/dashboard', icon: <DashboardIcon />, label: 'Dashboard' },
  { path: '/assets',    icon: <DeviceHubIcon />,  label: 'Assets' },
  { path: '/scans',     icon: <RadarIcon />,       label: 'Scans' },
  { path: '/findings',  icon: <BugReportIcon />,   label: 'Findings' },
  { path: '/reports',   icon: <AssessmentIcon />,  label: 'Reports' },
];
const BOTTOM = [
  { path: '/notifications', icon: <NotificationsIcon />, label: 'Notifications' },
  { path: '/users',         icon: <PeopleIcon />,        label: 'Team' },
  { path: '/audit',         icon: <HistoryIcon />,       label: 'Audit Log' },
];

export const Sidebar: React.FC = () => {
  const nav = useNavigate();
  const loc = useLocation();
  const user = useAppSelector(s => s.auth.user);
  const mode = useAppSelector(s => s.theme.mode);

  const Item = ({ path, icon, label }: { path: string; icon: React.ReactNode; label: string }) => {
    const active = loc.pathname.startsWith(path);
    return (
      <ListItemButton onClick={() => nav(path)} sx={{
        borderRadius: 2, mb: 0.5, mx: 1,
        bgcolor: active ? 'primary.main' + '22' : 'transparent',
        color: active ? 'primary.main' : 'text.secondary',
        '&:hover': { bgcolor: 'primary.main' + '11', color: 'primary.main' },
        borderLeft: active ? '3px solid' : '3px solid transparent',
        borderColor: active ? 'primary.main' : 'transparent',
      }}>
        <ListItemIcon sx={{ color: 'inherit', minWidth: 36 }}>{icon}</ListItemIcon>
        <ListItemText primary={label} primaryTypographyProps={{ fontSize: '0.875rem', fontWeight: active ? 700 : 400 }} />
      </ListItemButton>
    );
  };

  return (
    <Box sx={{
      width: 240, flexShrink: 0, height: '100vh', position: 'sticky', top: 0,
      bgcolor: 'background.paper', borderRight: '1px solid', borderColor: 'divider',
      display: 'flex', flexDirection: 'column',
    }}>
      {/* Logo */}
      <Box sx={{ px: 3, py: 2.5, display: 'flex', alignItems: 'center', gap: 1.5 }}>
        <Box sx={{ width: 36, height: 36, borderRadius: 1.5, bgcolor: 'primary.main',
          display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
          <ShieldIcon sx={{ color: '#fff', fontSize: 22 }} />
        </Box>
        <Box>
          <Typography fontWeight={800} fontSize="1rem" lineHeight={1}>VulnX</Typography>
          <Typography variant="caption" color="text.secondary" lineHeight={1}>Security Platform</Typography>
        </Box>
      </Box>
      <Divider />

      {/* Nav */}
      <Box flex={1} overflow="auto" pt={1}>
        <Typography variant="caption" color="text.secondary" sx={{ px: 3, py: 1, display: 'block', fontWeight: 600, letterSpacing: '0.1em', textTransform: 'uppercase' }}>
          Main Menu
        </Typography>
        <List disablePadding>{NAV.map(n => <Item key={n.path} {...n} />)}</List>
        <Divider sx={{ my: 1 }} />
        <Typography variant="caption" color="text.secondary" sx={{ px: 3, py: 1, display: 'block', fontWeight: 600, letterSpacing: '0.1em', textTransform: 'uppercase' }}>
          Settings
        </Typography>
        <List disablePadding>{BOTTOM.map(n => <Item key={n.path} {...n} />)}</List>
      </Box>

      {/* User chip */}
      {user && (
        <Box sx={{ p: 2, borderTop: '1px solid', borderColor: 'divider' }}>
          <Box display="flex" alignItems="center" gap={1.5}>
            <Avatar sx={{ width: 34, height: 34, bgcolor: 'primary.main', fontSize: '0.8rem', fontWeight: 700 }}>
              {user.full_name.charAt(0).toUpperCase()}
            </Avatar>
            <Box minWidth={0}>
              <Typography fontSize="0.8rem" fontWeight={600} noWrap>{user.full_name}</Typography>
              <Typography fontSize="0.7rem" color="text.secondary" noWrap sx={{ textTransform: 'capitalize' }}>
                {user.role.replace('_', ' ')}
              </Typography>
            </Box>
          </Box>
        </Box>
      )}
    </Box>
  );
};
