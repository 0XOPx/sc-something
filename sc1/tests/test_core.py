import unittest

from moonlight_sc1 import CHANNEL_COUNT, MASTER_CLOCK_HZ, OUTPUT_RATE_HZ, SC1
from moonlight_sc1.dsp import apply_pan, apply_volume, mix_mono, mix_stereo, quantize_dac
from moonlight_sc1.fm import ALGORITHMS, Envelope, FMOperator, FMVoice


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
        self.assertEqual(self.chip.render_frame(), (-5888, -6144))
        self.assertEqual(self.chip.render_frame(), (0, 0))
        self.assertEqual(self.chip.render_frame(), (5888, 6144))

    def test_pcm_lower_sample_rate_holds_samples(self) -> None:
        self.chip.load_pcm(7, [8000, 16000], 8000)
        expected = (4096, 4096)
        for _ in range(4):
            self.assertEqual(self.chip.render_frame(), expected)
        self.assertEqual(self.chip.render_frame(), (7936, 7936))

    def test_pcm_pause_and_resume(self) -> None:
        self.chip.load_pcm(7, [1000, 2000], 32000)
        self.chip.channel(7).pause()
        self.assertEqual(self.chip.render_frame(), (0, 0))
        self.chip.channel(7).resume()
        self.assertEqual(self.chip.render_frame(), (512, 512))

    def test_fm_channels_do_not_use_the_pcm16_loader(self) -> None:
        with self.assertRaises(ValueError):
            self.chip.load_pcm(22, [0, 1], 32000)

    def test_six_fm_voices_each_have_four_operators(self) -> None:
        self.assertEqual(len(self.chip.fm_voices), 6)
        self.assertTrue(all(len(voice.operators) == 4 for voice in self.chip.fm_voices.values()))

    def test_eight_fm_algorithms_exist(self) -> None:
        self.assertEqual(len(ALGORITHMS), 8)
        for algorithm in range(8):
            self.chip.fm_channel(17).set_algorithm(algorithm)
            self.assertEqual(self.chip.fm_channel(17).algorithm, algorithm)

    def test_fm_voice_generates_integer_audio(self) -> None:
        voice = FMVoice(17)
        for operator in voice.operators:
            operator.envelope.configure(attack_frames=1, decay_frames=1, sustain_level=255, release_frames=1)
        voice.note_on(440)
        samples = [voice.render() for _ in range(64)]
        self.assertTrue(any(sample != 0 for sample in samples))
        self.assertTrue(all(isinstance(sample, int) for sample in samples))

    def test_fm_note_controls(self) -> None:
        self.chip.fm_note_on(17, 440)
        self.assertTrue(self.chip.fm_channel(17).enabled)
        self.assertTrue(self.chip.channel(17).enabled)
        self.chip.fm_note_off(17)
        self.assertTrue(all(operator.envelope.stage == "release" for operator in self.chip.fm_channel(17).operators))

    def test_fm_operator_parameters(self) -> None:
        operator = FMOperator()
        operator.set_multiplier(200)
        operator.set_detune(-4)
        operator.set_output_level(128)
        self.assertEqual(operator.multiplier_x100, 200)
        self.assertEqual(operator.detune_hz, -4)
        self.assertEqual(operator.output_level, 128)

    def test_adsr_envelope(self) -> None:
        envelope = Envelope(attack_frames=2, decay_frames=2, sustain_level=128, release_frames=2)
        envelope.note_on()
        self.assertEqual(envelope.tick(), 127)
        self.assertEqual(envelope.tick(), 255)
        self.assertEqual(envelope.tick(), 192)
        self.assertEqual(envelope.tick(), 128)
        envelope.note_off()
        self.assertEqual(envelope.tick(), 64)
        self.assertEqual(envelope.tick(), 0)

    def test_volume_and_pan(self) -> None:
        self.assertEqual(apply_volume(1000, 255), 1000)
        self.assertEqual(apply_volume(1000, 0), 0)
        self.assertEqual(apply_pan(1000, 0), (1000, 0))
        self.assertEqual(apply_pan(1000, 255), (0, 1000))

    def test_integer_mixing(self) -> None:
        self.assertEqual(mix_stereo([(1000, -1000), (500, 500)]), (1500, -500))
        self.assertEqual(mix_mono([(1000, -1000)]), 0)

    def test_eight_bit_dac_quantization(self) -> None:
        self.assertEqual(quantize_dac(0), 0)
        self.assertEqual(quantize_dac(8 * 256 + 100), 8 * 256)
        self.assertEqual(quantize_dac(8 * 256 + 128), 9 * 256)
        self.assertEqual(quantize_dac(-8 * 256 - 128), -9 * 256)
        self.assertEqual(quantize_dac(32767), 127 * 256)
        self.assertEqual(quantize_dac(-32768), -128 * 256)

    def test_dac_quantization_applies_to_mono_output(self) -> None:
        self.chip.set_output_mode("mono")
        self.chip.load_pcm(7, [1000], 32000)
        self.assertEqual(self.chip.render_frame(), 512)

    def test_register_access(self) -> None:
        self.chip.registers.write8(0x100, 0xA5)
        self.assertEqual(self.chip.registers.read8(0x100), 0xA5)
        self.chip.registers.write16(0x200, 0xBEEF)
        self.assertEqual(self.chip.registers.read16(0x200), 0xBEEF)

    def test_reset(self) -> None:
        self.chip.fm_note_on(17, 440)
        self.chip.reset()
        self.assertFalse(self.chip.channel(17).enabled)
        self.assertFalse(self.chip.fm_channel(17).enabled)
        self.assertEqual(self.chip.frame_count, 0)


if __name__ == "__main__":
    unittest.main()
