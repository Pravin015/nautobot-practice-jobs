"""
Job 03 — Interface Audit (Intermediate)
=========================================
Audit device interfaces for common misconfigurations.

CONCEPTS:
  - ObjectVar to select a specific device or location
  - Filtering querysets with complex conditions
  - Categorizing results (pass/warn/fail)
  - Practical network operations validation

WHAT TO DO:
  1. Read the existing audit checks
  2. Complete the TODO sections to add more checks
  3. Push to GitHub → Sync → Run against your lab devices
"""

from nautobot.apps.jobs import Job, ObjectVar, BooleanVar, register_jobs
from nautobot.dcim.models import Device, Location, Interface


class InterfaceAuditJob(Job):
    """Audit device interfaces for naming standards, descriptions, and configuration."""

    location = ObjectVar(
        model=Location,
        required=False,
        description="Filter to a specific location (leave empty for all)",
    )
    check_descriptions = BooleanVar(
        description="Flag interfaces missing descriptions",
        default=True,
    )

    class Meta:
        name = "Practice 03: Interface Audit"
        description = "Checks interfaces for naming compliance, missing descriptions, and standard configurations."
        has_sensitive_variables = False

    def run(self, location, check_descriptions):
        self.logger.info("=" * 50)
        self.logger.info("INTERFACE AUDIT")
        self.logger.info("=" * 50)

        # Get devices — optionally filtered by location
        if location:
            devices = Device.objects.filter(location=location)
            self.logger.info(f"Auditing devices in: {location.name}")
        else:
            devices = Device.objects.all()
            self.logger.info("Auditing ALL devices")

        if not devices.exists():
            self.logger.warning("No devices found to audit!")
            return "No devices found."

        total_issues = 0
        total_interfaces = 0
        devices_audited = 0

        for device in devices:
            interfaces = Interface.objects.filter(device=device)
            iface_count = interfaces.count()

            if iface_count == 0:
                self.logger.warning(f"{device.name}: No interfaces found!")
                total_issues += 1
                continue

            devices_audited += 1
            total_interfaces += iface_count
            device_issues = 0

            # ── Check 1: Interfaces with no description ──────────
            if check_descriptions:
                no_desc = interfaces.filter(description="").count()
                if no_desc > 0:
                    self.logger.warning(
                        f"{device.name}: {no_desc}/{iface_count} interfaces missing description"
                    )
                    device_issues += no_desc

            # ── Check 2: Management interface exists ─────────────
            has_mgmt = interfaces.filter(
                name__in=["mgmt0", "Management0", "Management1", "me0", "fxp0"]
            ).exists()
            if not has_mgmt:
                self.logger.warning(f"{device.name}: No management interface found")
                device_issues += 1

            # ── Check 3: Enabled but not connected ───────────────
            enabled_no_cable = interfaces.filter(
                enabled=True,
                cable__isnull=True,
            ).exclude(
                name__startswith="Loopback"
            ).exclude(
                name__startswith="Vlan"
            )
            orphan_count = enabled_no_cable.count()
            if orphan_count > 3:
                self.logger.info(
                    f"{device.name}: {orphan_count} enabled interfaces with no cable"
                )

            # ── TODO 1: Check for duplicate interface descriptions ─
            # Find interfaces on this device that share the same
            # non-empty description (could indicate copy-paste errors)
            # Hint:
            #   from django.db.models import Count
            #   dupes = interfaces.exclude(description="").values("description") \
            #       .annotate(count=Count("id")).filter(count__gt=1)
            #   for d in dupes:
            #       self.logger.warning(f"{device.name}: Duplicate description '{d['description']}' on {d['count']} interfaces")
            #       device_issues += d["count"]

            # ── TODO 2: Validate interface naming convention ──────
            # Check that interface names follow standard patterns:
            #   - GigabitEthernet, TenGigabitEthernet, Ethernet
            #   - Loopback, Vlan, Management, Port-Channel
            # Flag any interface with a non-standard name
            # Hint:
            #   import re
            #   valid_prefixes = r"^(GigabitEthernet|TenGigE|Ethernet|eth|ge-|xe-|et-|Loopback|Vlan|Management|mgmt|Port-[Cc]hannel|ae|lo|me|fxp)"
            #   for iface in interfaces:
            #       if not re.match(valid_prefixes, iface.name):
            #           self.logger.warning(f"{device.name}: Non-standard interface name: {iface.name}")
            #           device_issues += 1

            # ── TODO 3: Check for interfaces with MTU != 1500 ────
            # Some interfaces may have non-standard MTU settings
            # Report any interface where MTU is set and != 1500
            # (exclude management and loopback interfaces)
            # Hint:
            #   non_standard_mtu = interfaces.exclude(mtu__isnull=True) \
            #       .exclude(mtu=1500) \
            #       .exclude(name__startswith="Loopback") \
            #       .exclude(name__startswith="mgmt")
            #   for iface in non_standard_mtu:
            #       self.logger.info(f"{device.name}: {iface.name} has non-standard MTU: {iface.mtu}")

            if device_issues == 0:
                self.logger.success(f"{device.name}: All checks passed ({iface_count} interfaces)")
            else:
                total_issues += device_issues

        # ── Summary ──────────────────────────────────────────────
        self.logger.info("")
        self.logger.info("--- AUDIT SUMMARY ---")
        self.logger.info(f"Devices audited: {devices_audited}")
        self.logger.info(f"Total interfaces: {total_interfaces}")

        if total_issues > 0:
            self.logger.failure(f"Total issues found: {total_issues}")
        else:
            self.logger.success("All interfaces passed audit checks!")

        return f"Audited {total_interfaces} interfaces on {devices_audited} devices. Issues: {total_issues}"


register_jobs(InterfaceAuditJob)
