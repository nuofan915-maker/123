# -*- coding: utf-8 -*-
import unittest
import wave
from unit_convert.ui_sound import STYLES, SoundFeedback


class SoundAssetsTest(unittest.TestCase):
    def test_all_styles_have_short_wav_files(self):
        feedback = SoundFeedback()
        for label, style in STYLES.items():
            feedback.set_style(label)
            self.assertEqual(feedback.style, style)
            for kind in ("hover", "click"):
                path = feedback.paths[style, kind]
                with self.subTest(style=style, kind=kind):
                    with wave.open(str(path), "rb") as sound:
                        self.assertEqual(sound.getnchannels(), 1)
                        self.assertLess(sound.getnframes() / sound.getframerate(), .2)
