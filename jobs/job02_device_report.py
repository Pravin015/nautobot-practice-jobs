"""
Job 02 — Device Inventory Report (Beginner)
=============================================
Generate a summary report of all devices in Nautobot.

CONCEPTS:
  - Querying Django ORM models (Device, Location, etc.)
  - Aggregation with .count(), .values(), .annotate()
  - Structured logging output
  - BooleanVar for optional behavior

WHAT TO DO:
  1. Read the existing code — it reports device counts by location
  2. Complete TODO sections to add more report sections
  3. Push to GitHub → Sync → Run
"""

from nautobot.apps.jobs import Job, BooleanVar, register_jobs
from nautobot.dcim.models import Device, Location, Interface
from nautobot.extras.models import Role
from django.db.models import Count


class DeviceInventoryReport(Job):
    """Generates a comprehensive device inventory report."""

    show_details = BooleanVar(
        description="Show detailed per-device information",
        default=False,
    )

    class Meta:
        name = "Practice 02: Device Inventory Report"
        description = "Scans all devices and generates a summary report with counts by location, role, and type."
        has_sensitive_variables = False

    def run(self, show_details):
        self.logger.info("=" * 50)
        self.logger.info("DEVICE INVENTORY REPORT")
        self.logger.info("=" * 50)

        devices = Device.objects.all()
        total = devices.count()

        if total == 0:
            self.logger.warning("No devices found in Nautobot!")
            return "No devices to report on."

        # ── Section 1: Summary ───────────────────────────────────
        self.logger.info(f"Total Devices: {total}")

        active = devices.filter(status__name="Active").count()
        self.logger.info(f"Active Devices: {active}")
        self.logger.info(f"Non-Active Devices: {total - active}")

        # ── Section 2: Devices by Location ───────────────────────
        self.logger.info("")
        self.logger.info("--- Devices by Location ---")

        locations = (
            Device.objects.values("location__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        for loc in locations:
            name = loc["location__name"] or "No Location"
            self.logger.info(f"  {name}: {loc['count']} devices")

        # ── Section 3: Devices by Role ───────────────────────────
        self.logger.info("")
        self.logger.info("--- Devices by Role ---")

        roles = (
            Device.objects.values("role__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )
        for role in roles:
            name = role["role__name"] or "No Role"
            self.logger.info(f"  {name}: {role['count']} devices")

        # ── TODO 1: Add "Devices by Manufacturer" section ────────
        # Hint: Query Device.objects.values("device_type__manufacturer__name")
        #       .annotate(count=Count("id")).order_by("-count")
        #       Log each manufacturer and its device count

        # ── TODO 2: Add "Devices by Device Type" section ─────────
        # Hint: Query Device.objects.values("device_type__model")
        #       .annotate(count=Count("id")).order_by("-count")

        # ── TODO 3: Add interface count summary ──────────────────
        # Hint: total_interfaces = Interface.objects.count()
        #       avg = total_interfaces / total if total > 0 else 0
        #       Log total interfaces and average per device

        # ── Section 4: Detailed per-device list (optional) ───────
        if show_details:
            self.logger.info("")
            self.logger.info("--- Device Details ---")
            for device in devices.order_by("name"):
                ip = device.primary_ip4 or "No IP"
                role = device.role.name if device.role else "No Role"
                loc = device.location.name if device.location else "No Location"
                self.logger.info(
                    f"  {device.name} | {role} | {loc} | {ip}"
                )

        # ── TODO 4: Add a "Data Quality" section ─────────────────
        # Count how many devices are missing:
        #   - primary_ip4 (device.primary_ip4 is None)
        #   - platform (device.platform is None)
        #   - serial number (device.serial == "" or None)
        # Log warnings for each missing count
        # Hint: no_ip = devices.filter(primary_ip4__isnull=True).count()

        self.logger.success(f"Report complete — {total} devices analyzed.")
        return f"Inventory report generated for {total} devices."


register_jobs(DeviceInventoryReport)
