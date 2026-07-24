#!/bin/bash

echo "Welcome to Crab file manager uninstaller!"

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root or using sudo."
  exit 1
fi

sudo rm /usr/bin/crab
sudo rm /usr/bin/crab-bin
