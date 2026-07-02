# -*- coding: utf-8 -*-

import unittest

from streamlit.testing.v1 import AppTest


class StreamlitAppTestCase(unittest.TestCase):
    def build_app(self):
        app = AppTest.from_file("app.py", default_timeout=20)
        app.run()
        self.assertEqual(len(app.exception), 0)
        return app

    @staticmethod
    def fill_2x2(app, values):
        for widget, value in zip(app.text_input, values):
            widget.set_value(value)
        app.run()

    def test_unique_solution_and_stale_result_reset(self):
        app = self.build_app()
        self.fill_2x2(app, ["1", "1", "2", "1", "-1", "0"])
        self.assertFalse(app.button[-1].disabled)

        app.button[-1].click().run()
        self.assertEqual(len(app.exception), 0)
        self.assertTrue(app.session_state["calculated"])
        self.assertEqual(app.session_state["result"].status, "unique")

        app.text_input[0].set_value("2").run()
        self.assertFalse(app.session_state["calculated"])
        self.assertIsNone(app.session_state["result"])

    def test_solution_classification_is_renderable(self):
        cases = [
            (["1", "1", "2", "2", "2", "5"], "none"),
            (["1", "1", "2", "2", "2", "4"], "infinite"),
            (["1/2", "1/3", "5/6", "2/3", "-1/4", "5/12"], "unique"),
        ]
        for values, expected in cases:
            with self.subTest(expected=expected):
                app = self.build_app()
                self.fill_2x2(app, values)
                app.button[-1].click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(app.session_state["result"].status, expected)


if __name__ == "__main__":
    unittest.main()
