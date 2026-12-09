#!/data/data/com.termux/files/usr/bin/bash
cd ~/Radar-popusta
git pull --rebase origin main
python radar.py && python marketi_i_apoteke.py
