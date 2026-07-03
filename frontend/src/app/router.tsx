import React from 'react';
import { createBrowserRouter, Navigate } from 'react-router-dom';
import { AppLayout } from '../components/layout/AppLayout';
import { LoginPage } from '../pages/LoginPage';
import { DashboardPage } from '../pages/DashboardPage';
import { AssetsPage } from '../pages/AssetsPage';
import { ScansPage } from '../pages/ScansPage';
import { NewScanPage } from '../pages/NewScanPage';
import { ScanDetailPage } from '../pages/ScanDetailPage';
import { FindingsPage } from '../pages/FindingsPage';
import { ReportsPage } from '../pages/ReportsPage';
import { NotificationsPage } from '../pages/NotificationsPage';
import { UsersPage } from '../pages/UsersPage';
import { AuditLogPage } from '../pages/AuditLogPage';
import { ProtectedRoute } from './ProtectedRoute';

export const router = createBrowserRouter([
  { path: '/login', element: <LoginPage /> },
  {
    path: '/', element: <ProtectedRoute><AppLayout /></ProtectedRoute>,
    children: [
      { index: true, element: <Navigate to="/dashboard" replace /> },
      { path: 'dashboard', element: <DashboardPage /> },
      { path: 'assets', element: <AssetsPage /> },
      { path: 'scans', element: <ScansPage /> },
      { path: 'scans/new', element: <NewScanPage /> },
      { path: 'scans/:id', element: <ScanDetailPage /> },
      { path: 'findings', element: <FindingsPage /> },
      { path: 'reports', element: <ReportsPage /> },
      { path: 'notifications', element: <NotificationsPage /> },
      { path: 'users', element: <UsersPage /> },
      { path: 'audit', element: <AuditLogPage /> },
    ],
  },
]);
