from dataclasses import dataclass, field

from .config import OUTPUT_RATE_HZ


SINE_TABLE = (0, 804, 1608, 2410, 3212, 4011, 4808, 5602, 6393, 7179, 7962, 8739, 9512, 10278, 11039, 11793, 12539, 13279, 14010, 14732, 15446, 16151, 16846, 17530, 18204, 18868, 19519, 20159, 20787, 21403, 22005, 22594, 23170, 23731, 24279, 24811, 25329, 25832, 26319, 26790, 27245, 27683, 28105, 28510, 28898, 29268, 29621, 29956, 30273, 30571, 30852, 31113, 31356, 31580, 31785, 31971, 32137, 32285, 32412, 32521, 32609, 32678, 32728, 32757, 32767, 32757, 32728, 32678, 32609, 32521, 32412, 32285, 32137, 31971, 31785, 31580, 31356, 31113, 30852, 30571, 30273, 29956, 29621, 29268, 28898, 28510, 28105, 27683, 27245, 26790, 26319, 25832, 25329, 24811, 24279, 23731, 23170, 22594, 22005, 21403, 20787, 20159, 19519, 18868, 18204, 17530, 16846, 16151, 15446, 14732, 14010, 13279, 12539, 11793, 11039, 10278, 9512, 8739, 7962, 7179, 6393, 5602, 4808, 4011, 3212, 2410, 1608, 804, 0, -804, -1608, -2410, -3212, -4011, -4808, -5602, -6393, -7179, -7962, -8739, -9512, -10278, -11039, -11793, -12539, -13279, -14010, -14732, -15446, -16151, -16846, -17530, -18204, -18868, -19519, -20159, -20787, -21403, -22005, -22594, -23170, -23731, -24279, -24811, -25329, -25832, -26319, -26790, -27245, -27683, -28105, -28510, -28898, -29268, -29621, -29956, -30273, -30571, -30852, -31113, -31356, -31580, -31785, -31971, -32137, -32285, -32412, -32521, -32609, -32678, -32728, -32757, -32767, -32757, -32728, -32678, -32609, -32521, -32412, -32285, -32137, -31971, -31785, -31580, -31356, -31113, -30852, -30571, -30273, -29956, -29621, -29268, -28898, -28510, -28105, -27683, -27245, -26790, -26319, -25832, -25329, -24811, -24279, -23731, -23170, -22594, -22005, -21403, -20787, -20159, -19519, -18868, -18204, -17530, -16846, -16151, -15446, -14732, -14010, -13279, -12539, -11793, -11039, -10278, -9512, -8739, -7962, -7179, -6393, -5602, -4808, -4011, -3212, -2410, -1608, -804)
ALGORITHMS = (
    ((), ((0, 1), (1, 2), (2, 3)), (3,)),
    ((), ((0, 2), (1, 2), (2, 3)), (3,)),
    ((), ((0, 1), (2, 3)), (1, 3)),
    ((), ((0, 1), (1, 2)), (2, 3)),
    ((), ((0, 1), (2, 3)), (1, 3)),
    ((), ((0, 1),), (1, 2, 3)),
    ((), ((0, 1),), (1, 2, 3)),
    ((), (), (0, 1, 2, 3)),
)


@dataclass
class Envelope:
    attack_frames: int = 320
    decay_frames: int = 3200
    sustain_level: int = 192
    release_frames: int = 3200
    level: int = 0
    stage: str = "off"
    counter: int = 0
    release_start: int = 0

    def __post_init__(self) -> None:
        self._validate()

    def _validate(self) -> None:
        if self.attack_frames < 1 or self.decay_frames < 1 or self.release_frames < 1:
            raise ValueError("Envelope times must be at least one output frame")
        if not 0 <= self.sustain_level <= 255:
            raise ValueError("Sustain level must be between 0 and 255")

    def configure(
        self,
        attack_frames: int | None = None,
        decay_frames: int | None = None,
        sustain_level: int | None = None,
        release_frames: int | None = None,
    ) -> None:
        if attack_frames is not None:
            self.attack_frames = attack_frames
        if decay_frames is not None:
            self.decay_frames = decay_frames
        if sustain_level is not None:
            self.sustain_level = sustain_level
        if release_frames is not None:
            self.release_frames = release_frames
        self._validate()

    def note_on(self) -> None:
        self.level = 0
        self.counter = 0
        self.stage = "attack"

    def note_off(self) -> None:
        if self.stage != "off":
            self.release_start = self.level
            self.counter = 0
            self.stage = "release"

    def tick(self) -> int:
        if self.stage == "attack":
            self.counter += 1
            self.level = min(255, self.counter * 255 // self.attack_frames)
            if self.counter >= self.attack_frames:
                self.level = 255
                self.counter = 0
                self.stage = "decay"
        elif self.stage == "decay":
            self.counter += 1
            drop = (255 - self.sustain_level) * self.counter // self.decay_frames
            self.level = max(self.sustain_level, 255 - drop)
            if self.counter >= self.decay_frames:
                self.level = self.sustain_level
                self.counter = 0
                self.stage = "sustain"
        elif self.stage == "release":
            self.counter += 1
            self.level = max(0, self.release_start * (self.release_frames - self.counter) // self.release_frames)
            if self.counter >= self.release_frames:
                self.level = 0
                self.counter = 0
                self.stage = "off"
        return self.level


@dataclass
class FMOperator:
    multiplier_x100: int = 100
    detune_hz: int = 0
    output_level: int = 255
    envelope: Envelope = field(default_factory=Envelope)
    phase: int = 0

    def set_multiplier(self, value: int) -> None:
        if not 1 <= value <= 1600:
            raise ValueError("Multiplier must be between 0.01x and 16.00x")
        self.multiplier_x100 = value

    def set_detune(self, value: int) -> None:
        if not -1000 <= value <= 1000:
            raise ValueError("Detune must be between -1000 and 1000 Hz")
        self.detune_hz = value

    def set_output_level(self, value: int) -> None:
        if not 0 <= value <= 255:
            raise ValueError("Operator output level must be between 0 and 255")
        self.output_level = value


@dataclass
class FMVoice:
    channel_number: int
    algorithm: int = 0
    base_frequency_hz: int = 440
    operators: list[FMOperator] = field(default_factory=lambda: [FMOperator() for _ in range(4)])
    enabled: bool = False

    def __post_init__(self) -> None:
        if len(self.operators) != 4:
            raise ValueError("An SC1 FM voice must contain exactly four operators")
        self.set_algorithm(self.algorithm)

    def set_algorithm(self, value: int) -> None:
        if not 0 <= value <= 7:
            raise ValueError("FM algorithm must be between 0 and 7")
        self.algorithm = value

    def set_frequency(self, value: int) -> None:
        if value < 0:
            raise ValueError("FM frequency cannot be negative")
        self.base_frequency_hz = value

    def note_on(self, frequency_hz: int | None = None) -> None:
        if frequency_hz is not None:
            self.set_frequency(frequency_hz)
        self.enabled = True
        for operator in self.operators:
            operator.phase = 0
            operator.envelope.note_on()

    def note_off(self) -> None:
        for operator in self.operators:
            operator.envelope.note_off()

    def render(self, output_rate_hz: int = OUTPUT_RATE_HZ) -> int:
        if not self.enabled:
            return 0
        _, routes, carriers = ALGORITHMS[self.algorithm]
        outputs = [0, 0, 0, 0]
        for index, operator in enumerate(self.operators):
            modulation = sum(outputs[source] for source, target in routes if target == index)
            frequency = max(0, self.base_frequency_hz + operator.detune_hz)
            increment = frequency * operator.multiplier_x100 * (1 << 32) // (output_rate_hz * 100)
            phase = (operator.phase + modulation * 32768 + increment) & 0xFFFFFFFF
            operator.phase = (operator.phase + increment) & 0xFFFFFFFF
            wave = SINE_TABLE[(phase >> 24) & 255]
            envelope_level = operator.envelope.tick()
            outputs[index] = wave * operator.output_level * envelope_level // (255 * 255)
        if all(operator.envelope.stage == "off" for operator in self.operators):
            self.enabled = False
        return sum(outputs[index] for index in carriers) // len(carriers)
