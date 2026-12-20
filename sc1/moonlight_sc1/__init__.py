from .channels import Channel
from .config import (
    CHANNEL_COUNT,
    CHANNEL_LAYOUT,
    MASTER_CLOCK_HZ,
    OUTPUT_RATE_HZ,
)
from .core import SC1
from .fm import Envelope, FMOperator, FMVoice
from .registers import RegisterMap

__all__ = [
    "SC1",
    "Channel",
    "Envelope",
    "FMOperator",
    "FMVoice",
    "RegisterMap",
    "CHANNEL_COUNT",
    "CHANNEL_LAYOUT",
    "MASTER_CLOCK_HZ",
    "OUTPUT_RATE_HZ",
]
