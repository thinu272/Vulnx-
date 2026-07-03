import React from 'react';
import { Card, CardContent, Typography } from '@mui/material';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts';

interface Props { data: { scanner: string; total_findings: number; avg_duration_s: number }[]; }

export const ScannerPerfChart: React.FC<Props> = ({ data }) => (
  <Card>
    <CardContent>
      <Typography variant="h6" fontWeight={700} mb={2}>Scanner Performance</Typography>
      <ResponsiveContainer width="100%" height={250}>
        <BarChart data={data} layout="vertical" margin={{ left: 20 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#1f2937" />
          <XAxis type="number" tick={{ fontSize: 11, fill: '#94a3b8' }} />
          <YAxis dataKey="scanner" type="category" tick={{ fontSize: 11, fill: '#94a3b8' }} width={90} />
          <Tooltip contentStyle={{ background: '#111827', border: '1px solid #1f2937', borderRadius: 8 }}
            formatter={(v: number, name: string) => [name === 'total_findings' ? v + ' findings' : v + 's avg', name]} />
          <Bar dataKey="total_findings" fill="#0ea5e9" radius={[0, 4, 4, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </CardContent>
  </Card>
);
