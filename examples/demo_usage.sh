#!/usr/bin/env bash
python main.py -i data/input.json --mode process --min-priority 3 --status open
python main.py -i data/input.json --mode analyze --status open -v
python main.py -i data/input.json --mode stats
