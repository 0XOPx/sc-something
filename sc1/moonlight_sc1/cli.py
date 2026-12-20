import argparse
import wave
from pathlib import Path

from .core import SC1


def main() -> None:
    parser = argparse.ArgumentParser(prog="sc1", description="Moonlight SC1 emulator")
    parser.add_argument("--frames", type=int, default=32000)
    parser.add_argument("--output", type=Path, default=Path("sc1-output.wav"))
    parser.add_argument("--mode", choices=("mono", "stereo"), default="stereo")
    args = parser.parse_args()

    chip = SC1()
    chip.set_output_mode(args.mode)
    rendered = chip.render(args.frames)

    channels = 1 if args.mode == "mono" else 2
    with wave.open(str(args.output), "wb") as output:
        output.setnchannels(channels)
        output.setsampwidth(2)
        output.setframerate(chip.output_rate_hz)
        if channels == 1:
            payload = bytearray()
            for sample in rendered:
                payload.extend(int(sample).to_bytes(2, "little", signed=True))
        else:
            payload = bytearray()
            for left, right in rendered:
                payload.extend(int(left).to_bytes(2, "little", signed=True))
                payload.extend(int(right).to_bytes(2, "little", signed=True))
        output.writeframes(payload)

    print(f"Rendered {args.frames} frames to {args.output}")
