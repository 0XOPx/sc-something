MASTER_CLOCK_HZ = 3_579_545
OUTPUT_RATE_HZ = 32_000
CHANNEL_COUNT = 22
PCM_CHANNEL_COUNT = 6
PCM_MIN_RATE_HZ = 8_000
PCM_MAX_RATE_HZ = 32_000
MAX_CHANNEL_VOLUME = 255
OUTPUT_MIN = -32768
OUTPUT_MAX = 32767

CHANNEL_LAYOUT = (
    ("pulse", 1, 2),
    ("triangle", 3, 4),
    ("sawtooth", 5, 6),
    ("pcm16", 7, 12),
    ("noise", 13, 16),
    ("fm4", 17, 22),
)
