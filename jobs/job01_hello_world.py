"""
Job 01 — Hello World Job (Beginner)
=====================================
Your FIRST Nautobot Job! This teaches the basic structure.

CONCEPTS:
  - Job class and Meta inner class
  - Logger methods (info, success, warning, failure)
  - register_jobs() to make the job discoverable
  - StringVar for user input

WHAT TO DO:
  1. Read through the completed code — understand the pattern
  2. Complete the TODO sections
  3. Push to GitHub → Sync in Nautobot → Run the job
"""

from nautobot.apps.jobs import Job, StringVar, BooleanVar, register_jobs


class HelloWorldJob(Job):
    """A simple hello world job to learn the basics."""

    # ── User Inputs ──────────────────────────────────────────────
    your_name = StringVar(
        description="Enter your name",
        default="Student",
    )
    shout = BooleanVar(
        description="SHOUT the greeting in uppercase?",
        default=False,
    )

    class Meta:
        name = "Practice 01: Hello World"
        description = "A simple greeting job to learn the Nautobot Job framework basics."
        has_sensitive_variables = False

    def run(self, your_name, shout):
        """Main job logic — this method runs when you click 'Run'."""

        self.logger.info("Job 01 — Hello World is starting!")

        # Build the greeting message
        greeting = f"Hello, {your_name}! Welcome to Nautobot Jobs."

        if shout:
            greeting = greeting.upper()

        self.logger.success(greeting)

        # ── TODO 1: Add a warning if the name is empty ───────────
        # Hint: if not your_name or your_name.strip() == "":
        #           self.logger.warning("...")

        # ── TODO 2: Log the current date and time ────────────────
        # Hint: from datetime import datetime
        #       now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        #       self.logger.info(f"Job ran at: {now}")

        # ── TODO 3: Count total devices and log the count ────────
        # Hint: from nautobot.dcim.models import Device
        #       count = Device.objects.count()
        #       self.logger.info(f"Total devices in Nautobot: {count}")

        return f"Greeted {your_name} successfully!"


register_jobs(HelloWorldJob)
