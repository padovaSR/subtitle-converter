from datetime import timedelta
from io import StringIO
from unittest import TestCase
from unittest.mock import patch

import srt

from merge import FixSubGaps


class FixSubGapsTests(TestCase):
    def test_overlapping_cues_keep_both_lines(self):
        source = (
            "1\n00:00:01,000 --> 00:00:04,000\nCan you hear me?\n\n"
            "2\n00:00:03,500 --> 00:00:04,100\nYes.\n"
        )
        cues = list(srt.parse(source))

        with patch("merge.WORK_TEXT", StringIO()) as output:
            FixSubGaps(cues, mingap=100)
            first, second = srt.parse(output.getvalue())

        self.assertEqual((first.content, second.content), ("Can you hear me?", "Yes."))
        self.assertEqual(first.start, timedelta(seconds=1))
        self.assertEqual(second.end, timedelta(milliseconds=4100))
        self.assertEqual(second.start - first.end, timedelta(milliseconds=100))

    def test_cues_keep_their_timings_when_the_gap_does_not_fit(self):
        source = (
            "1\n00:00:01,000 --> 00:00:01,040\nYes.\n\n"
            "2\n00:00:01,020 --> 00:00:01,080\nNo.\n"
        )
        cues = list(srt.parse(source))

        with patch("merge.WORK_TEXT", StringIO()) as output:
            FixSubGaps(cues, mingap=100)
            self.assertEqual(
                list(srt.parse(output.getvalue())), list(srt.parse(source))
            )
