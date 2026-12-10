"""Regression tests for the actual first notebook cell and native Tk window."""
import json
import os
from pathlib import Path
import tempfile
import tkinter as tk
import unittest
from unittest.mock import patch


class DirectStartupTests(unittest.TestCase):
    def test_notebook_first_cell_maps_complete_window(self):
        original = tk.Tk
        try:
            probe = original()
            probe.destroy()
        except tk.TclError as error:
            self.skipTest(str(error))
        project = Path(__file__).resolve().parent
        notebook = json.loads((project / 'VisitorBookingSystem_test.ipynb').read_text(encoding='utf-8'))
        cell = next(c for c in notebook['cells'] if c['cell_type'] == 'code')
        seen = []

        def tracked(*args, **kwargs):
            root = original(*args, **kwargs)
            def inspect_window():
                try:
                    app = root.booking_app
                    seen.append((bool(root.winfo_ismapped()), app.current_title, len(app.nav_buttons)))
                finally:
                    root.destroy()
            root.after(2000, inspect_window)
            return root

        old_cwd = Path.cwd()
        try:
            os.chdir(project)
            with tempfile.TemporaryDirectory() as tmp, patch.object(tk, 'Tk', tracked):
                marker = Path(tmp) / 'ready'
                with patch.dict(os.environ, {'SSCBS_READY_FILE': str(marker)}):
                    exec(compile(''.join(cell['source']), 'notebook-launch-cell', 'exec'), {})
                self.assertTrue(marker.exists())
                self.assertEqual(seen, [(True, 'Discover. Explore. Experience.', 17)])
        finally:
            os.chdir(old_cwd)
