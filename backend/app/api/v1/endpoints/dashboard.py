"""
Dashboard aggregation endpoint: all card metrics + chart series data in a single call
to minimise frontend round-trips.
"""
from datetime import datetime, timedelta
from collections import defaultdict

from fastapi import APIRouter, Depends
from app.core.security import get_current_user, CurrentUser
from app.models.scan import Scan, ScanStatus
from app.models.asset import Asset
from app.models.finding import Finding, Severity

router = APIRouter()


@router.get("")
async def dashboard(user: CurrentUser = Depends(get_current_user)):
    org = user.org_id

    # ── Cards ──────────────────────────────────────────────────────────────
    total_assets   = await Asset.find(Asset.org_id == org, Asset.is_active == True).count()
    active_scans   = await Scan.find(Scan.org_id == org, Scan.status == ScanStatus.RUNNING).count()
    completed_scans = await Scan.find(Scan.org_id == org, Scan.status == ScanStatus.COMPLETED).count()

    sev_counts = {}
    for sev in Severity:
        sev_counts[sev.value] = await Finding.find(Finding.org_id == org, Finding.severity == sev).count()

    # ── Risk Trend: findings-per-day for last 30 days ─────────────────────
    cutoff = datetime.utcnow() - timedelta(days=30)
    recent_findings = await Finding.find(Finding.org_id == org, Finding.created_at >= cutoff).to_list()
    by_day: dict[str, dict] = defaultdict(lambda: {"critical": 0, "high": 0, "medium": 0, "low": 0})
    for f in recent_findings:
        day = f.created_at.strftime("%Y-%m-%d")
        by_day[day][f.severity] = by_day[day].get(f.severity, 0) + 1
    risk_trend = [{"date": d, **counts} for d, counts in sorted(by_day.items())]

    # ── CVSS Distribution ─────────────────────────────────────────────────
    all_findings = await Finding.find(Finding.org_id == org).to_list()
    cvss_buckets = {"0-3": 0, "3-6": 0, "6-8": 0, "8-10": 0, "N/A": 0}
    for f in all_findings:
        s = f.cvss_score
        if s is None:
            cvss_buckets["N/A"] += 1
        elif s < 3:
            cvss_buckets["0-3"] += 1
        elif s < 6:
            cvss_buckets["3-6"] += 1
        elif s < 8:
            cvss_buckets["6-8"] += 1
        else:
            cvss_buckets["8-10"] += 1

    # ── Scanner Performance: avg duration + findings count per scanner ─────
    from app.models.scan import ScanJob
    jobs = await ScanJob.find(ScanJob.org_id == org).to_list()
    scanner_stats: dict[str, dict] = defaultdict(lambda: {"runs": 0, "total_duration": 0.0, "total_findings": 0})
    for j in jobs:
        ss = scanner_stats[j.scanner]
        ss["runs"] += 1
        ss["total_duration"] += j.duration_seconds or 0
        ss["total_findings"] += j.findings_count
    scanner_perf = [
        {
            "scanner": sc,
            "runs": v["runs"],
            "avg_duration_s": round(v["total_duration"] / v["runs"], 1) if v["runs"] else 0,
            "total_findings": v["total_findings"],
        }
        for sc, v in scanner_stats.items()
    ]

    # ── Recent Activity (last 10 scans) ────────────────────────────────────
    recent_scans = await Scan.find(Scan.org_id == org).sort(-Scan.created_at).limit(10).to_list()
    recent_activity = [
        {"id": str(s.id), "asset_id": s.asset_id, "scan_type": s.scan_type,
         "status": s.status, "created_at": s.created_at, "findings_summary": s.findings_summary}
        for s in recent_scans
    ]

    return {
        "cards": {
            "total_assets": total_assets,
            "active_scans": active_scans,
            "completed_scans": completed_scans,
            **sev_counts,
        },
        "charts": {
            "risk_trend": risk_trend,
            "vulnerability_distribution": [
                {"severity": k, "count": v} for k, v in sev_counts.items()
            ],
            "cvss_distribution": [{"range": k, "count": v} for k, v in cvss_buckets.items()],
            "scanner_performance": scanner_perf,
        },
        "recent_activity": recent_activity,
    }
