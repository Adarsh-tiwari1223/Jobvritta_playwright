"""
Application-wide constants and default runtime parameter settings.
"""

import os

DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "60000"))

# Purchase Order (/showPurchase) constants
PURCHASE_PATH = "/showPurchase"
PO_DEFAULT_STATUS = "Joined"
PO_ENDED_STATUS = "Ended"
PO_HISTORY_STATUSES = [PO_DEFAULT_STATUS, PO_ENDED_STATUS]
PO_COOLDOWN_WAIT_SECONDS = int(os.getenv("PO_COOLDOWN_WAIT_SECONDS", "615"))
PO_DEFAULT_BUYING_RATE = "60"

PO_STEP1_TITLE = "Position Information"
PO_STEP4_TITLE = "Sub Vendor Information"
