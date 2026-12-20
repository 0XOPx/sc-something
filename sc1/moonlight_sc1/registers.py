class RegisterMap:
    CHANNEL_BASE = 0x0000
    CHANNEL_STRIDE = 0x0010
    MASTER_CONTROL = 0x0200
    MASTER_STATUS = 0x0201
    TIMER_BASE = 0x0210
    DMA_BASE = 0x0240
    IRQ_STATUS = 0x0280

    def __init__(self) -> None:
        self._bytes = bytearray(0x10000)

    def read8(self, address: int) -> int:
        self._validate_address(address)
        return self._bytes[address]

    def write8(self, address: int, value: int) -> None:
        self._validate_address(address)
        if not 0 <= value <= 255:
            raise ValueError("8-bit register values must be between 0 and 255")
        self._bytes[address] = value

    def read16(self, address: int) -> int:
        self._validate_address(address)
        self._validate_address(address + 1)
        return self._bytes[address] | (self._bytes[address + 1] << 8)

    def write16(self, address: int, value: int) -> None:
        self._validate_address(address)
        self._validate_address(address + 1)
        if not 0 <= value <= 65535:
            raise ValueError("16-bit register values must be between 0 and 65535")
        self._bytes[address] = value & 255
        self._bytes[address + 1] = value >> 8

    @staticmethod
    def _validate_address(address: int) -> None:
        if not 0 <= address <= 0xFFFF:
            raise ValueError("Register address must be between 0x0000 and 0xFFFF")
