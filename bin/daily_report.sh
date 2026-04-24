#!/bin/bash
# ION-Logic Daily Report Generator

echo "=========================================="
echo "ION-Logic Daily Report Generator"
echo "=========================================="
echo ""

cd /storage/emulated/0/Download/ION-Logic

# Run the report generator
python scripts/daily_report.py

echo ""
echo "=========================================="
echo "Reports saved in results/ directory"
echo "=========================================="
echo ""
echo "View reports:"
echo "  cat results/daily_report_*.txt"
echo ""
