"""Regression checks for the trend line in PDF reports; synthetic data only."""
import importlib.util
import unittest


@unittest.skipUnless(importlib.util.find_spec("reportlab"), "reportlab is not installed")
class PdfTrendTests(unittest.TestCase):
    def render(self, bars):
        import generate_pdf
        from reportlab.lib.styles import getSampleStyleSheet
        style = getSampleStyleSheet()["Normal"]
        text = generate_pdf._inline(f"_Last 8 runs:_ {bars}", style).getPlainText()
        return text.split()[-1]

    def test_every_bar_height_can_repeat_without_losing_a_run(self):
        for bar in "▁▂▃▄▅▆▇█":
            for count in range(2, 9):
                with self.subTest(bar=bar, count=count):
                    self.assertEqual(len(self.render(bar * count)), count)

    def test_similar_high_scores_followed_by_a_drop(self):
        self.assertEqual(len(self.render("▇▇▇▇▇▇█▁")), 8)


if __name__ == "__main__":
    unittest.main()
