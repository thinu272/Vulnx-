import React from 'react';
import { Card, CardContent, Typography, Box } from '@mui/material';
import { PieChart, Pie, Cell, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const COLORS: Record<string, string> = {
  critical: '#7f1d1d', high: '#b91c1c', medium: '#d97706', low: '#2563eb', info: '#475569',
};

interface Props { data: { severity: string; count: number }[]; }

export const VulnDistChart: React.FC<Props> = ({ data }) => (
  <Card>
    <CardContent>
      <Typography variant="h6" fontWeight={700} mb={2}>Vulnerability Distribution</Typography>
      <ResponsiveContainer width="100%" height={250}>
        <PieChart>
          <Pie data={data} dataKey="count" nameKey="severity" cx="50%" cy="50%" outerRadius={90} label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}>
            {data.map((entry) => <Cell key={entry.severity} fill={COLORS[entry.severity] ?? '#64748b'} />)}
          </Pie>
          <Tooltip contentStyle={{ background: '#111827', border: '1px solid #1f2937', borderRadius: 8 }} />
        </PieChart>
      </ResponsiveContainer>
    </CardContent>
  </Card>
);
