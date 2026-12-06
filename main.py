#!/usr/bin/env python3
"""Deterministic entry program for the Dec 6 2026 world-news image.

Copies the bundled entry.png to /output/entry.png. No network, no
clock, no randomness: the same input always produces the same output.
"""
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
DST_DIR = "/output"
DST = os.path.join(DST_DIR, "entry.png")

os.makedirs(DST_DIR, exist_ok=True)
shutil.copyfile(SRC, DST)
print("wrote", DST)
