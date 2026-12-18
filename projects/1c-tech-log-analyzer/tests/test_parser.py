import tempfile
from pathlib import Path
import unittest

from techlog_analyzer.cli import main
from techlog_analyzer.parser import iter_events, parse_entry, _split_csv_quoted
from techlog_analyzer.report import analyze


class ParserTests(unittest.TestCase):
    def test_quoted_commas_and_equals(self):
        event = parse_entry("01:02.123456-7,TLOCK,SessionID=10,Context='a,b=x',Locks='r1,r2'", "x.log", 1)
        self.assertEqual(event.fields["Context"], "a,b=x")
        self.assertEqual(event.fields["Locks"], "r1,r2")

    def test_doubled_quote(self):
        self.assertEqual(_split_csv_quoted("Context='can''t,stop',level=2"), ["Context='can''t,stop'", "level=2"])
        self.assertEqual(parse_entry("01:02.123456-2,TLOCK,Context='can''t,stop'", "x", 1).fields["Context"], "can't,stop")

    def test_multiline_and_aggregation(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "sample.log"
            path.write_text("01:02.123456-3,TLOCK,SessionID=22,Context='step one\nstep two'\n01:03.123456-9,TDEADLOCK,SessionID=22\n01:04.123456-1,CALL,level=1\n", encoding="utf8")
            events = list(iter_events(path))
            self.assertEqual(len(events), 3)
            self.assertEqual(events[0].fields["Context"], "step one\nstep two")
            report = analyze(events)
            self.assertEqual(report.total_entries, 3)
            self.assertEqual(report.event_counts, {"TDEADLOCK": 1, "TLOCK": 1})
            self.assertEqual(report.affected_sessions, {"22": 2})

    def test_unparseable_line(self):
        self.assertIsNone(parse_entry("nonsense", "x", 1))

    def test_missing_path_exit_code(self):
        self.assertEqual(main(["/this/path/does/not/exist"]), 2)


if __name__ == "__main__":
    unittest.main()
