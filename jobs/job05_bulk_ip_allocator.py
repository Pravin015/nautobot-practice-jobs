"""
Job 05 — Bulk IP Address Allocator (Advanced)
===============================================
Allocate the next available IP from a prefix to devices missing primary IPs.

CONCEPTS:
  - ObjectVar with model queryset filtering
  - Creating new objects in the database
  - Error handling and rollback awareness
  - Working with IP address models (Prefix, IPAddress)

WHAT TO DO:
  1. Study how the job finds available IPs in a prefix
  2. Complete the TODOs to add validation and assignment
  3. Push to GitHub → Sync → Run with dry_run=True first!

WARNING: This job CREATES objects in the database!
         Always test with dry_run=True first.
"""

from nautobot.apps.jobs import Job, ObjectVar, BooleanVar, IntegerVar, register_jobs
from nautobot.dcim.models import Device, Location, Interface
from nautobot.ipam.models import Prefix, IPAddress, Namespace
from nautobot.extras.models import Status
import netaddr


class BulkIPAllocatorJob(Job):
    """Allocate IPs from a prefix to devices that are missing a primary IP."""

    location = ObjectVar(
        model=Location,
        description="Assign IPs to devices at this location",
    )
    prefix = ObjectVar(
        model=Prefix,
        description="Allocate IPs from this prefix (e.g., 10.0.1.0/24)",
    )
    dry_run = BooleanVar(
        description="Preview only — don't actually create IP addresses",
        default=True,
    )
    max_allocations = IntegerVar(
        description="Maximum number of IPs to allocate in one run",
        default=10,
        min_value=1,
        max_value=50,
    )

    class Meta:
        name = "Practice 05: Bulk IP Allocator"
        description = "Finds devices without a primary IP and allocates the next available address from a chosen prefix."
        has_sensitive_variables = False

    def run(self, location, prefix, dry_run, max_allocations):
        self.logger.info("=" * 50)
        self.logger.info("BULK IP ADDRESS ALLOCATOR")
        self.logger.info("=" * 50)

        mode = "DRY RUN" if dry_run else "LIVE"
        self.logger.info(f"Mode: {mode}")
        self.logger.info(f"Location: {location.name}")
        self.logger.info(f"Source prefix: {prefix.prefix}")
        self.logger.info(f"Max allocations: {max_allocations}")
        self.logger.info("")

        # ── Step 1: Find devices without a primary IP ────────────
        devices_no_ip = Device.objects.filter(
            location=location,
            primary_ip4__isnull=True,
            status__name="Active",
        ).order_by("name")

        count = devices_no_ip.count()
        self.logger.info(f"Found {count} active devices without primary IPv4")

        if count == 0:
            self.logger.success("All active devices already have primary IPs!")
            return "Nothing to do."

        # ── Step 2: Calculate available IPs in the prefix ────────
        network = netaddr.IPNetwork(str(prefix.prefix))
        existing_ips = set(
            IPAddress.objects.filter(
                host__startswith=str(network.network).rsplit(".", 1)[0]
            ).values_list("host", flat=True)
        )

        available_ips = []
        for ip in network.iter_hosts():
            if str(ip) not in existing_ips:
                available_ips.append(str(ip))
            if len(available_ips) >= max_allocations:
                break

        self.logger.info(
            f"Available IPs in {prefix.prefix}: {len(available_ips)} "
            f"(showing up to {max_allocations})"
        )

        if len(available_ips) == 0:
            self.logger.failure(f"No available IPs in {prefix.prefix}!")
            return "No available IPs."

        # ── Step 3: Allocate IPs to devices ──────────────────────
        allocated = 0
        active_status = Status.objects.get(name="Active")

        for device, ip_addr in zip(devices_no_ip[:max_allocations], available_ips):
            mgmt_iface = self._get_management_interface(device)

            if mgmt_iface is None:
                self.logger.warning(
                    f"  SKIP: {device.name} — no suitable interface for IP assignment"
                )
                continue

            mask_len = network.prefixlen
            full_ip = f"{ip_addr}/{mask_len}"

            if dry_run:
                self.logger.info(
                    f"  WOULD ASSIGN: {device.name} → {full_ip} on {mgmt_iface.name}"
                )
            else:
                # ── TODO 1: Create the IP address and assign it ──
                # Create an IPAddress object and assign to the interface
                # Then set it as the device's primary_ip4
                #
                # Hint (uncomment and complete):
                #   namespace = Namespace.objects.get(name="Global")
                #   ip_obj = IPAddress.objects.create(
                #       host=ip_addr,
                #       mask_length=mask_len,
                #       status=active_status,
                #       namespace=namespace,
                #   )
                #   mgmt_iface.ip_addresses.add(ip_obj)
                #   device.primary_ip4 = ip_obj
                #   device.save()
                #   self.logger.success(
                #       f"  ASSIGNED: {device.name} → {full_ip} on {mgmt_iface.name}"
                #   )

                self.logger.info(
                    f"  TODO: Assignment code not implemented yet! "
                    f"({device.name} → {full_ip})"
                )

            allocated += 1

        # ── Summary ──────────────────────────────────────────────
        self.logger.info("")
        self.logger.info("--- ALLOCATION SUMMARY ---")
        self.logger.info(f"Devices needing IPs: {count}")
        self.logger.info(f"IPs {'would be' if dry_run else ''} allocated: {allocated}")
        self.logger.info(f"IPs remaining in prefix: {len(available_ips) - allocated}")

        # ── TODO 2: Add a post-allocation verification ───────────
        # After allocating, re-query to confirm the IPs were saved
        # Hint:
        #   if not dry_run:
        #       still_missing = Device.objects.filter(
        #           location=location, primary_ip4__isnull=True,
        #           status__name="Active").count()
        #       self.logger.info(f"Devices still without IP: {still_missing}")

        # ── TODO 3: Generate a summary table ─────────────────────
        # Create a formatted table of all allocations
        # Hint: self.logger.info(f"{'Device':<20} {'IP Address':<18} {'Interface':<15}")

        if dry_run:
            self.logger.warning("DRY RUN — no changes were made. Re-run with dry_run=False to apply.")
        else:
            self.logger.success(f"Allocated {allocated} IP addresses.")

        return f"{'Would allocate' if dry_run else 'Allocated'} {allocated} IPs from {prefix.prefix}"

    def _get_management_interface(self, device):
        """Find the best interface to assign a management IP to."""
        mgmt_names = ["mgmt0", "Management0", "Management1", "me0", "fxp0", "Loopback0"]
        for name in mgmt_names:
            iface = Interface.objects.filter(device=device, name=name).first()
            if iface:
                return iface
        return Interface.objects.filter(device=device).first()


register_jobs(BulkIPAllocatorJob)
