"""Tests for output utilities."""

import pytest
import os
import tempfile
from pathlib import Path
from waresim.io.output import save_metrics_to_csv, print_metrics
from io import StringIO
import sys


class TestOutput:
    """Test suite for output utilities."""

    def test_save_metrics_to_csv(self):
        """Test saving metrics to CSV file."""
        metrics = {
            "tasks_completed": 45,
            "tasks_total": 50,
            "completion_rate": 0.9,
            "total_distance": 1234.5,
            "total_time": 3600.0,
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            filename = os.path.join(tmpdir, "results.csv")
            save_metrics_to_csv(metrics, filename)

            # Verify file was created
            assert os.path.exists(filename)

            # Verify file contents
            with open(filename, 'r') as f:
                content = f.read()
                assert "tasks_completed" in content
                assert "45" in content
                assert "tasks_total" in content
                assert "50" in content
                assert "completion_rate" in content
                assert "0.9" in content

    def test_save_metrics_to_csv_creates_directory(self):
        """Test that save_metrics_to_csv creates directories if needed."""
        metrics = {
            "tasks_completed": 10,
            "tasks_total": 10,
            "completion_rate": 1.0,
            "total_distance": 100.0,
            "total_time": 100.0,
        }

        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a nested path that doesn't exist
            filename = os.path.join(tmpdir, "subdir", "nested", "results.csv")
            save_metrics_to_csv(metrics, filename)

            # Verify file was created in nested directory
            assert os.path.exists(filename)

    def test_print_metrics(self, capsys):
        """Test printing metrics to console."""
        metrics = {
            "tasks_completed": 45,
            "tasks_total": 50,
            "completion_rate": 0.9,
            "total_distance": 1234.5,
            "total_time": 3600.0,
        }

        print_metrics(metrics)

        captured = capsys.readouterr()
        output = captured.out

        assert "45/50" in output
        assert "90.0%" in output
        assert "1234.5" in output
        assert "3600.0" in output

    def test_print_metrics_zero_completion(self, capsys):
        """Test printing metrics with zero completion."""
        metrics = {
            "tasks_completed": 0,
            "tasks_total": 10,
            "completion_rate": 0.0,
            "total_distance": 0.0,
            "total_time": 0.0,
        }

        print_metrics(metrics)

        captured = capsys.readouterr()
        output = captured.out

        assert "0/10" in output
        assert "0.0%" in output
        assert "0.0m" in output

    def test_print_metrics_full_completion(self, capsys):
        """Test printing metrics with full completion."""
        metrics = {
            "tasks_completed": 100,
            "tasks_total": 100,
            "completion_rate": 1.0,
            "total_distance": 5000.0,
            "total_time": 7200.0,
        }

        print_metrics(metrics)

        captured = capsys.readouterr()
        output = captured.out

        assert "100/100" in output
        assert "100.0%" in output
        assert "5000.0" in output
