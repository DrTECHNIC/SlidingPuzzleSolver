import io
import tkinter as tk
import unittest
from unittest.mock import patch

from main import main


class MainTests(unittest.TestCase):
    def test_display_unavailable(self):
        with patch('main.tk.Tk', side_effect=tk.TclError('no display')), \
                patch('sys.stderr', new_callable=io.StringIO) as stderr, \
                patch('builtins.input', side_effect=AssertionError('Unexpected input')):
            self.assertEqual(main(), 1)
        self.assertIn('no display', stderr.getvalue())

    def test_interface_initialization_failure(self):
        with patch('main.tk.Tk') as tk_class, \
                patch('main.PuzzleGUI', side_effect=tk.TclError('widget error')), \
                patch('sys.stderr', new_callable=io.StringIO) as stderr:
            self.assertEqual(main(), 1)
        tk_class.return_value.destroy.assert_called_once_with()
        tk_class.return_value.mainloop.assert_not_called()
        self.assertIn('widget error', stderr.getvalue())

    def test_normal_exit(self):
        with patch('main.tk.Tk') as tk_class, patch('main.PuzzleGUI') as gui_class:
            self.assertEqual(main(), 0)
        gui_class.assert_called_once_with(tk_class.return_value)
        tk_class.return_value.mainloop.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
