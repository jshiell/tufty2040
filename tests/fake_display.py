"""Desktop stand-in for a PicoGraphics PEN_P4 display on the Tufty 2040."""

WIDTH = 320
HEIGHT = 240
PALETTE_SIZE = 16


class FakeDisplay:
    def __init__(self):
        self.buffer = bytearray(WIDTH * HEIGHT // 2)
        self.written = bytearray(WIDTH * HEIGHT)
        self.palette = []
        self.updates = 0
        self.backlight = None
        self._pen = 0

    def __buffer__(self, flags):
        return memoryview(self.buffer)

    def create_pen(self, r, g, b):
        if len(self.palette) == PALETTE_SIZE:
            raise ValueError("create_pen failed. No matching colour or space in palette!")
        self.palette.append((r, g, b))
        return len(self.palette) - 1

    def set_pen(self, pen):
        self._pen = pen & 0xF

    def rectangle(self, x, y, w, h):
        for row in range(max(y, 0), min(y + h, HEIGHT)):
            for column in range(max(x, 0), min(x + w, WIDTH)):
                self._set_pixel(row * WIDTH + column)

    def clear(self):
        self.rectangle(0, 0, WIDTH, HEIGHT)

    def update(self):
        self.updates += 1

    def set_backlight(self, brightness):
        if not 0.0 <= brightness <= 1.0:
            raise ValueError("brightness out of range. Expected 0.0 to 1.0")
        self.backlight = brightness

    def pixel(self, x, y):
        index = y * WIDTH + x
        return (self.buffer[index // 2] >> self._shift(index)) & 0xF

    def _set_pixel(self, index):
        shift = self._shift(index)
        kept = self.buffer[index // 2] & ~(0xF << shift)
        self.buffer[index // 2] = kept | (self._pen << shift)
        self.written[index] = 1

    @staticmethod
    def _shift(index):
        return 0 if index & 1 else 4
