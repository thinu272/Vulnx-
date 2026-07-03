export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type ScanStatus = 'queued' | 'running' | 'completed' | 'failed' | 'stopped';
export type AssetType = 'website' | 'domain' | 'ip_address' | 'cidr' | 'cloud_asset' | 'api_endpoint';

export interface Asset {
  id: string; name: string; type: AssetType; value: string;
  owner?: string; tags: string[]; technologies: string[];
  risk_score: number; last_scan_at?: string; created_at: string;
}
export interface Scan {
  id: string; asset_id: string; scan_type: string; scanners: string[];
  status: ScanStatus; progress_percent: number;
  findings_summary: Record<string, number>;
  started_at?: string; finished_at?: string; created_at: string;
}
export interface Finding {
  id: string; scan_id: string; asset_id: string; scanner: string;
  title: string; severity: Severity; cvss_score?: number;
  cwe?: string; cve?: string; description: string; evidence: string;
  recommendation: string; references: string[]; screenshot_url?: string;
  status: string; created_at: string;
}
export interface DashboardData {
  cards: { total_assets: number; active_scans: number; completed_scans: number;
           critical: number; high: number; medium: number; low: number; info: number };
  charts: {
    risk_trend: { date: string; critical: number; high: number; medium: number; low: number }[];
    vulnerability_distribution: { severity: string; count: number }[];
    cvss_distribution: { range: string; count: number }[];
    scanner_performance: { scanner: string; runs: number; avg_duration_s: number; total_findings: number }[];
  };
  recent_activity: Scan[];
}
export interface User { id: string; email: string; full_name: string; role: string; org_id: string; }
export interface AuthTokens { access_token: string; refresh_token: string; token_type: string; }
