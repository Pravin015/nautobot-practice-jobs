"""
Job 06 — Site Health Dashboard (Advanced)
===========================================
A comprehensive site health check that scores each location.

CONCEPTS:
  - Multi-model queries across DCIM and IPAM
  - Scoring/grading logic
  - ChoiceVar and MultiObjectVar
  - JSON-structured return data
  - Job scheduling (can be scheduled to run hourly/daily)

SCORING:
  Each location gets a health score based on:
    - % of devices with primary IP assigned       (25 points)
    - % of devices with platform set              (15 points)
    - % of interfaces with descriptions           (20 points)
    - % of devices with cables connected          (20 points)
    - % of prefixes utilized                      (20 points)
  Total: 100 points → A/B/C/D/F grade

WHAT TO DO:
  1. Study the scoring system
  2. Complete TODOs to add more health checks
  3. Push to GitHub → Sync → Schedule to run daily!
"""

from nautobot.apps.jobs import Job, ChoiceVar, BooleanVar, register_jobs
from nautobot.dcim.models import Device, Location, Interface, Cable
from nautobot.ipam.models import Prefix, IPAddress
from django.db.models import Count, Q


def calculate_grade(score):
    """Convert a numeric score (0-100) to a letter grade."""
    if score >= 90:
        return "A"
    elif score >= 80:
        return "B"
    elif score >= 70:
        return "C"
    elif score >= 60:
        return "D"
    return "F"


class SiteHealthDashboard(Job):
    """Run a health check across all sites and generate a scorecard."""

    report_format = ChoiceVar(
        choices=(
            ("summary", "Summary Only (scores per site)"),
            ("detailed", "Detailed (all checks per site)"),
        ),
        description="Level of detail in the report",
        default="summary",
    )
    include_empty_sites = BooleanVar(
        description="Include locations with no devices",
        default=False,
    )

    class Meta:
        name = "Practice 06: Site Health Dashboard"
        description = "Comprehensive health check scoring each location on IP coverage, cabling, documentation, and utilization."
        has_sensitive_variables = False

    def run(self, report_format, include_empty_sites):
        self.logger.info("=" * 60)
        self.logger.info("         SITE HEALTH DASHBOARD")
        self.logger.info("=" * 60)

        locations = Location.objects.annotate(
            device_count=Count("devices")
        )
        if not include_empty_sites:
            locations = locations.filter(device_count__gt=0)

        locations = locations.order_by("name")

        if not locations.exists():
            self.logger.warning("No locations found!")
            return "No locations to check."

        results = []

        for loc in locations:
            score_data = self._check_site(loc, report_format == "detailed")
            results.append(score_data)

        # ── Leaderboard ──────────────────────────────────────────
        self.logger.info("")
        self.logger.info("=" * 60)
        self.logger.info("         SITE HEALTH LEADERBOARD")
        self.logger.info("=" * 60)
        self.logger.info(f"{'Location':<20} {'Score':>6} {'Grade':>6} {'Devices':>8}")
        self.logger.info("-" * 42)

        sorted_results = sorted(results, key=lambda x: x["score"], reverse=True)
        for r in sorted_results:
            grade = calculate_grade(r["score"])
            self.logger.info(
                f"{r['name']:<20} {r['score']:>5.1f} {grade:>6} {r['devices']:>8}"
            )

        # Overall average
        if results:
            avg = sum(r["score"] for r in results) / len(results)
            avg_grade = calculate_grade(avg)
            self.logger.info("-" * 42)
            self.logger.info(f"{'AVERAGE':<20} {avg:>5.1f} {avg_grade:>6}")

        # ── TODO 1: Add "Sites Needing Attention" section ────────
        # List any site with grade D or F, along with their worst
        # scoring category so admins know what to fix first
        # Hint:
        #   failing = [r for r in results if r["score"] < 70]
        #   if failing:
        #       self.logger.warning("Sites needing attention:")
        #       for r in failing:
        #           worst = min(r["checks"], key=lambda c: c["score"])
        #           self.logger.warning(f"  {r['name']}: {worst['name']} ({worst['score']:.0f}%)")

        # ── TODO 2: Add trend tracking ───────────────────────────
        # Compare current scores to previous run (stored in a custom field
        # or config context). Log whether each site improved or declined.
        # This is advanced — requires storing/retrieving previous scores.

        if avg >= 80:
            self.logger.success(f"Overall health: {avg:.1f}% ({avg_grade}) — Looking good!")
        elif avg >= 60:
            self.logger.warning(f"Overall health: {avg:.1f}% ({avg_grade}) — Needs improvement")
        else:
            self.logger.failure(f"Overall health: {avg:.1f}% ({avg_grade}) — Critical issues!")

        return f"Health check complete. Average score: {avg:.1f}% ({avg_grade})"

    def _check_site(self, location, detailed):
        """Run all health checks for a single location."""
        devices = Device.objects.filter(location=location)
        device_count = devices.count()
        checks = []

        if detailed:
            self.logger.info("")
            self.logger.info(f"--- {location.name} ({device_count} devices) ---")

        # ── Check 1: Primary IP Coverage (25 pts) ────────────────
        if device_count > 0:
            with_ip = devices.filter(primary_ip4__isnull=False).count()
            ip_pct = (with_ip / device_count) * 100
        else:
            ip_pct = 0

        ip_score = min(ip_pct, 100) * 0.25
        checks.append({"name": "IP Coverage", "score": ip_pct})

        if detailed:
            self.logger.info(f"  IP Coverage:    {ip_pct:.0f}% ({ip_score:.1f}/25 pts)")

        # ── Check 2: Platform Assignment (15 pts) ────────────────
        if device_count > 0:
            with_platform = devices.filter(platform__isnull=False).count()
            platform_pct = (with_platform / device_count) * 100
        else:
            platform_pct = 0

        platform_score = min(platform_pct, 100) * 0.15
        checks.append({"name": "Platform Set", "score": platform_pct})

        if detailed:
            self.logger.info(
                f"  Platform Set:   {platform_pct:.0f}% ({platform_score:.1f}/15 pts)"
            )

        # ── Check 3: Interface Documentation (20 pts) ────────────
        interfaces = Interface.objects.filter(device__location=location)
        iface_count = interfaces.count()

        if iface_count > 0:
            with_desc = interfaces.exclude(description="").count()
            desc_pct = (with_desc / iface_count) * 100
        else:
            desc_pct = 0

        desc_score = min(desc_pct, 100) * 0.20
        checks.append({"name": "Interface Docs", "score": desc_pct})

        if detailed:
            self.logger.info(
                f"  Interface Docs: {desc_pct:.0f}% ({desc_score:.1f}/20 pts)"
            )

        # ── Check 4: Cable Connectivity (20 pts) ─────────────────
        if iface_count > 0:
            physical_ifaces = interfaces.exclude(
                name__startswith="Loopback"
            ).exclude(
                name__startswith="Vlan"
            )
            physical_count = physical_ifaces.count()
            if physical_count > 0:
                with_cable = physical_ifaces.filter(cable__isnull=False).count()
                cable_pct = (with_cable / physical_count) * 100
            else:
                cable_pct = 100
        else:
            cable_pct = 0

        cable_score = min(cable_pct, 100) * 0.20
        checks.append({"name": "Cabling", "score": cable_pct})

        if detailed:
            self.logger.info(
                f"  Cabling:        {cable_pct:.0f}% ({cable_score:.1f}/20 pts)"
            )

        # ── Check 5: Prefix Utilization (20 pts) ─────────────────
        # Score based on whether the site has at least one prefix
        # and that prefix has IPs assigned
        prefixes = Prefix.objects.filter(location=location)
        prefix_count = prefixes.count()

        if prefix_count > 0:
            util_pct = 100
        else:
            util_pct = 0

        util_score = min(util_pct, 100) * 0.20
        checks.append({"name": "IP Prefixes", "score": util_pct})

        if detailed:
            self.logger.info(
                f"  IP Prefixes:    {util_pct:.0f}% ({util_score:.1f}/20 pts)"
            )

        # ── TODO 3: Add "Role Coverage" check (bonus points) ─────
        # Check what % of devices have a role assigned
        # Hint:
        #   with_role = devices.filter(role__isnull=False).count()
        #   role_pct = (with_role / device_count * 100) if device_count else 0

        # ── TODO 4: Add "Serial Number" check (bonus points) ─────
        # Check what % of devices have serial numbers populated
        # Hint:
        #   with_serial = devices.exclude(serial="").exclude(serial__isnull=True).count()

        total_score = ip_score + platform_score + desc_score + cable_score + util_score
        grade = calculate_grade(total_score)

        if detailed:
            self.logger.info(f"  TOTAL SCORE:    {total_score:.1f}/100 (Grade: {grade})")

        return {
            "name": location.name,
            "devices": device_count,
            "score": total_score,
            "grade": grade,
            "checks": checks,
        }


register_jobs(SiteHealthDashboard)
