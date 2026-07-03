import React from 'react';
import { AppBar, Toolbar, Typography, IconButton, Box, InputBase, Tooltip } from '@mui/material';
import LightModeIcon from '@mui/icons-material/LightMode';
import DarkModeIcon from '@mui/icons-material/DarkMode';
import LogoutIcon from '@mui/icons-material/Logout';
import NotificationsNoneIcon from '@mui/icons-material/NotificationsNone';
import SearchIcon from '@mui/icons-material/Search';
import { useAppDispatch, useAppSelector } from '../../hooks/useAppDispatch';
import { toggleTheme } from '../../store/themeSlice';
import { logout } from '../../store/authSlice';
import { useNavigate } from 'react-router-dom';

export const TopBar: React.FC<{ title?: string }> = ({ title }) => {
  const dispatch = useAppDispatch();
  const mode = useAppSelector(s => s.theme.mode);
  const nav = useNavigate();

  return (
    <AppBar position="sticky" elevation={0} sx={{
      bgcolor: 'background.paper', borderBottom: '1px solid', borderColor: 'divider', color: 'text.primary',
    }}>
      <Toolbar sx={{ gap: 2 }}>
        {title && <Typography fontWeight={700} fontSize="1.1rem">{title}</Typography>}
        <Box flex={1} />
        <Box sx={{ display: 'flex', alignItems: 'center', bgcolor: 'action.hover', borderRadius: 2, px: 1.5, py: 0.5, gap: 1 }}>
          <SearchIcon sx={{ fontSize: 18, color: 'text.secondary' }} />
          <InputBase placeholder="Search…" sx={{ fontSize: '0.875rem', width: 180 }} />
        </Box>
        <Tooltip title={mode === 'dark' ? 'Light mode' : 'Dark mode'}>
          <IconButton onClick={() => dispatch(toggleTheme())} size="small">
            {mode === 'dark' ? <LightModeIcon /> : <DarkModeIcon />}
          </IconButton>
        </Tooltip>
        <Tooltip title="Notifications">
          <IconButton size="small"><NotificationsNoneIcon /></IconButton>
        </Tooltip>
        <Tooltip title="Logout">
          <IconButton size="small" onClick={() => { dispatch(logout()); nav('/login'); }}>
            <LogoutIcon />
          </IconButton>
        </Tooltip>
      </Toolbar>
    </AppBar>
  );
};
