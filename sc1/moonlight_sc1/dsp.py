from .config import OUTPUT_MAX, OUTPUT_MIN


PHASE_MASK = 0xFFFF


def triangle_wave(phase: int) -> int:
    position = phase & PHASE_MASK
    if position < 16384:
        return position * 2
    if position < 49152:
        return 32767 - (position - 16384) * 2
    return -32768 + (position - 49152) * 2


def sawtooth_wave(phase: int) -> int:
    return ((phase & PHASE_MASK) - 32768)


def pulse_wave(phase: int, duty: int) -> int:
    threshold = (PHASE_MASK + 1) * duty // 100
    return 32767 if (phase & PHASE_MASK) < threshold else -32768


def noise_wave(state: int) -> tuple[int, int]:
    value = state & 0xFFFFFFFF
    value ^= (value << 13) & 0xFFFFFFFF
    value ^= value >> 17
    value ^= (value << 5) & 0xFFFFFFFF
    value &= 0xFFFFFFFF
    if value == 0:
        value = 1
    return (32767 if value & 1 else -32768), value


def clamp16(value: int) -> int:
    return max(OUTPUT_MIN, min(OUTPUT_MAX, value))


def apply_volume(sample: int, volume: int) -> int:
    return sample * volume // 255


def apply_pan(sample: int, pan: int) -> tuple[int, int]:
    left = sample * (255 - pan) // 255
    right = sample * pan // 255
    return left, right


def mix_stereo(channels: list[tuple[int, int]]) -> tuple[int, int]:
    left = sum(pair[0] for pair in channels)
    right = sum(pair[1] for pair in channels)
    return clamp16(left), clamp16(right)


def mix_mono(channels: list[tuple[int, int]]) -> int:
    left = sum(pair[0] for pair in channels)
    right = sum(pair[1] for pair in channels)
    return clamp16((left + right) // 2)

 
def quantize_dac(sample: int) -> int:
    value = clamp16(sample)
    if value >= 0:
        level = (value + 128) // 256
    else:
        level = -((-value + 128) // 256)
    level = max(-128, min(127, level))
    return level * 256
