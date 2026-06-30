"""
Job 04 — Device Naming Compliance (Intermediate)
==================================================
Validates that device hostnames follow your organization's naming standard.

CONCEPTS:
  - Regular expressions for pattern matching
  - ChoiceVar for picking a naming standard
  - StringVar for custom regex patterns
  - Generating remediation suggestions

NAMING STANDARD EXAMPLES:
  Pattern: {location}-{role}-{number}
  Valid:   nyc-edge-01, sfo-core-02, lon-acc-03
  Invalid: Switch1, my-device, NYC_CORE_01

WHAT TO DO:
  1. Understand the regex-based naming validation
  2. Complete TODOs to add more naming standards and remediation
  3. Push to GitHub → Sync → Run
"""

import re
from nautobot.apps.jobs import Job, ChoiceVar, StringVar, BooleanVar, register_jobs
from nautobot.dcim.models import Device


NAMING_STANDARDS = {
    "location-role-number": {
        "pattern": r"^[a-z]{3}-[a-z]+-\d{2}$",
        "example": "nyc-edge-01, sfo-core-02",
        "description": "{3-letter-location}-{role}-{2-digit-number}",
    },
    "location-role-type-number": {
        "pattern": r"^[a-z]{3}-[a-z]+-[a-z]+-\d{2}$",
        "example": "nyc-edge-rtr-01",
        "description": "{location}-{role}-{type}-{number}",
    },
    "datacenter-rack-unit": {
        "pattern": r"^[A-Z]{2,4}\d?-R\d{1,3}-U\d{1,2}$",
        "example": "NYC1-R42-U10",
        "description": "{DC}{floor}-R{rack}-U{unit}",
    },
}


class NamingComplianceJob(Job):
    """Check that all device names match the organizational naming standard."""

    naming_standard = ChoiceVar(
        choices=(
            ("location-role-number", "Location-Role-Number (nyc-edge-01)"),
            ("location-role-type-number", "Location-Role-Type-Number (nyc-edge-rtr-01)"),
            ("datacenter-rack-unit", "Datacenter-Rack-Unit (NYC1-R42-U10)"),
            ("custom", "Custom Regex Pattern"),
        ),
        description="Select the naming standard to validate against",
        default="location-role-number",
    )
    custom_pattern = StringVar(
        description="Custom regex pattern (only used if 'Custom' is selected above)",
        default="",
        required=False,
    )
    auto_suggest = BooleanVar(
        description="Generate suggested compliant names for non-compliant devices",
        default=True,
    )

    class Meta:
        name = "Practice 04: Naming Compliance Check"
        description = "Validates device hostnames against organizational naming standards using regex patterns."
        has_sensitive_variables = False

    def run(self, naming_standard, custom_pattern, auto_suggest):
        self.logger.info("=" * 50)
        self.logger.info("DEVICE NAMING COMPLIANCE CHECK")
        self.logger.info("=" * 50)

        # Determine the regex pattern to use
        if naming_standard == "custom":
            if not custom_pattern:
                self.logger.failure("Custom pattern selected but no regex provided!")
                return "Failed — no custom pattern."
            pattern = custom_pattern
            example = "your custom pattern"
        else:
            standard = NAMING_STANDARDS[naming_standard]
            pattern = standard["pattern"]
            example = standard["example"]

        self.logger.info(f"Standard: {naming_standard}")
        self.logger.info(f"Pattern:  {pattern}")
        self.logger.info(f"Example:  {example}")
        self.logger.info("")

        devices = Device.objects.all().order_by("name")
        total = devices.count()
        compliant = 0
        non_compliant = []

        for device in devices:
            if re.match(pattern, device.name):
                compliant += 1
                self.logger.success(f"  PASS: {device.name}")
            else:
                non_compliant.append(device)
                self.logger.warning(f"  FAIL: {device.name}")

        # ── Summary ──────────────────────────────────────────────
        self.logger.info("")
        self.logger.info("--- COMPLIANCE SUMMARY ---")
        self.logger.info(f"Total devices:     {total}")
        self.logger.info(f"Compliant:         {compliant}")
        self.logger.info(f"Non-compliant:     {len(non_compliant)}")

        if total > 0:
            pct = (compliant / total) * 100
            self.logger.info(f"Compliance rate:   {pct:.1f}%")

        # ── Auto-suggest compliant names ─────────────────────────
        if auto_suggest and non_compliant:
            self.logger.info("")
            self.logger.info("--- SUGGESTED RENAMES ---")
            for device in non_compliant:
                suggestion = self._suggest_name(device)
                self.logger.info(f"  {device.name}  →  {suggestion}")

        # ── TODO 1: Add a "Duplicate Name Check" ─────────────────
        # Find devices that share the same name (shouldn't happen but
        # can with multi-tenancy). Use:
        #   from django.db.models import Count
        #   dupes = Device.objects.values("name").annotate(
        #       count=Count("id")).filter(count__gt=1)
        #   for d in dupes:
        #       self.logger.failure(f"Duplicate name: {d['name']} ({d['count']} devices)")

        # ── TODO 2: Check for special characters ─────────────────
        # Flag devices with spaces, underscores, or uppercase letters
        # (depending on your standard)
        # Hint:
        #   for device in devices:
        #       if " " in device.name:
        #           self.logger.warning(f"{device.name}: contains spaces")
        #       if "_" in device.name:
        #           self.logger.warning(f"{device.name}: contains underscores")

        # ── TODO 3: Validate location prefix matches actual location
        # For "location-role-number" standard, check that the 3-letter
        # prefix matches the device's assigned location
        # Hint:
        #   for device in devices:
        #       if device.location:
        #           expected_prefix = device.location.name[:3].lower()
        #           actual_prefix = device.name[:3].lower()
        #           if expected_prefix != actual_prefix:
        #               self.logger.warning(
        #                   f"{device.name}: prefix '{actual_prefix}' doesn't match "
        #                   f"location '{device.location.name}' (expected '{expected_prefix}')")

        if non_compliant:
            self.logger.failure(
                f"Compliance check failed — {len(non_compliant)} devices need attention."
            )
        else:
            self.logger.success("All devices comply with the naming standard!")

        return f"{compliant}/{total} devices compliant ({pct:.1f}%)"

    def _suggest_name(self, device):
        """Generate a suggested compliant name based on device attributes."""
        loc = "unk"
        if device.location:
            loc = device.location.name[:3].lower()

        role = "dev"
        if device.role:
            role = device.role.name[:4].lower().replace(" ", "")

        num = "01"
        digits = re.findall(r"\d+", device.name)
        if digits:
            num = digits[-1].zfill(2)

        return f"{loc}-{role}-{num}"


register_jobs(NamingComplianceJob)
