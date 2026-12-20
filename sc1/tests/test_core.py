import unittest

from moonlight_sc1 import CHANNEL_COUNT, MASTER_CLOCK_HZ, OUTPUT_RATE_HZ, SC1
from moonlight_sc1.dsp import apply_pan, apply_volume, mix_mono, mix_stereo


class SC1CoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.chip = SC1()

    def test_hardware_configuration(self) -> None:
        self.assertEqual(CHANNEL_COUNT, 22)
        self.assertEqual(self.chip.master_clock_hz, MASTER_CLOCK_HZ)
        self.assertEqual(self.chip.output_rate_hz, OUTPUT_RATE_HZ)

    def test_channel_layout(self) -> None:
        self.assertEqual(len(self.chip.channels), 22)
        self.assertEqual([self.chip.channel(i).kind for i in (1, 2)], ["pulse", "pulse"])
        self.assertEqual([self.chip.channel(i).kind for i in (7, 12)], ["pcm16", "pcm16"])
        self.assertEqual([self.chip.channel(i).kind for i in (17, 22)], ["fm4", "fm4"])

    def test_output_shapes(self) -> None:
        self.assertEqual(self.chip.render_frame(), (0, 0))
        self.chip.set_output_mode("mono")
        self.assertEqual(self.chip.render_frame(), 0)

    def test_pulse_channel_generates_audio(self) -> None:
        channel = self.chip.channel(1)
        channel.enabled = True
        channel.frequency_hz = 440
        frames = self.chip.render(128)
        self.assertTrue(any(frame != (0, 0) for frame in frames))

    def test_pcm_playback(self) -> None:
        self.chip.load_pcm(7, [-12000, 0, 12000], 32000)
        self.assertEqual(self.chip.render_frame(), (-5977, -6024))
        self.assertEqual(self.chip.render_frame(), (0, 0))
        self.assertEqual(self.chip.render_frame(), (5976, 6023))

    def test_pcm_lower_sample_rate_holds_samples(self) -> None:
        self.chip.load_pcm(7, [8000, 16000], 8000)
        expected = (3984, 4015)
        for _ in range(4):
            self.assertEqual(self.chip.render_frame(), expected)
        self.assertEqual(self.chip.render_frame(), (7968, 8031))

    def test_pcm_pause_and_resume(self) -> None:
        self.chip.load_pcm(7, [1000, 2000], 32000)
        self.chip.channel(7).pause()
        self.assertEqual(self.chip.render_frame(), (0, 0))
        self.chip.channel(7).resume()
        self.assertEqual(self.chip.render_frame(), (498, 501))

    def test_fm_channels_do_not_use_the_pcm16_loader(self) -> None:
        with self.assertRaises(ValueError):
            self.chip.load_pcm(22, [0, 1], 32000)

    def test_volume_and_pan(self) -> None:
        self.assertEqual(apply_volume(1000, 255), 1000)
        self.assertEqual(apply_volume(1000, 0), 0)
        self.assertEqual(apply_pan(1000, 0), (1000, 0))
        self.assertEqual(apply_pan(1000, 255), (0, 1000))

    def test_integer_mixing(self) -> None:
        self.assertEqual(mix_stereo([(1000, -1000), (500, 500)]), (1500, -500))
        self.assertEqual(mix_mono([(1000, -1000)]), 0)

    def test_register_access(self) -> None:
        self.chip.registers.write8(0x100, 0xA5)
        self.assertEqual(self.chip.registers.read8(0x100), 0xA5)
        self.chip.registers.write16(0x200, 0xBEEF)
        self.assertEqual(self.chip.registers.read16(0x200), 0xBEEF)

    def test_reset(self) -> None:
        self.chip.channel(1).enabled = True
        self.chip.reset()
        self.assertFalse(self.chip.channel(1).enabled)
        self.assertEqual(self.chip.frame_count, 0)


if __name__ == "__main__":
    unittest.main()
