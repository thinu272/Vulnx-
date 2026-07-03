import React from 'react';
import { Card, CardContent, Typography } from '@mui/material';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

interface Props { data: { date: string; critical: number; high: number; medium: number; low: number }[]; }

export const RiskTrendChart: React.FC<Props> = ({ data }) => (
  <Card>
    <CardContent>
      <Typography variant="h6" fontWeight={700} mb={2}>Risk Trend (30 days)</Typography>
      <ResponsiveContainer width="100%" height={280}>
        <AreaChart data={data} margin={{ top: 5, right: 20, bottom: 5, left: 0 }}>
          <defs>
            {[['critical','#7f1d1d'],['high','#b91c1c'],['medium','#d97706'],['low','#2563eb']].map(([k,c]) => (
              <linearGradient key={k} id={`grad-${k}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={c} stopOpacity={0.4}/>
                <stop offset="95%" stopColor={c} stopOpacity={0}/>
              </linearGradient>
            ))}
          </defs>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
          <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#94a3b8' }} />
          <YAxis tick={{ fontSize: 11, fill: '#94a3b8' }} />
          <Tooltip contentStyle={{ background: '#111827', border: '1px solid #1f2937', borderRadius: 8 }} />
          <Legend />
          {(['critical','high','medium','low'] as const).map((s, i) => {
            const colors = ['#b91c1c','#ef4444','#f59e0b','#3b82f6'];
            return <Area key={s} type="monotone" dataKey={s} stroke={colors[i]} fill={`url(#grad-${s})`} strokeWidth={2}/>;
          })}
        </AreaChart>
      </ResponsiveContainer>
    </CardContent>
  </Card>
);
