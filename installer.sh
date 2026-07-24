#!/bin/bash

echo "Welcome to Crab file manager installer!"

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root or using sudo."
  exit 1
fi

if [ -f /etc/os-release ]; then
    . /etc/os-release
    OS=$ID
    OS_LIKE=$ID_LIKE
else
    echo "Cannot detect Linux distribution. /etc/os-release missing."
    exit 1
fi

echo "Detected OS: $OS"

case "$OS" in
    ubuntu|debian|pop|mint)
        echo "Installing dependencies..."
        apt-get update
        apt-get install -y python3 git python3-pip > /dev/null 2>&1
        ;;
    fedora|rhel|centos|rocky|almalinux)
        echo "Installing dependencies..."
        dnf install -y python3 git > /dev/null 2>&1
        ;;
    arch|manjaro)
        echo "Installing dependencies..."
        pacman -Sy --noconfirm python git > /dev/null 2>&1
        ;;
    opensuse*|suse)
        echo "Installing dependencies..."
        zypper refresh > /dev/null 2>&1
        zypper install -y python3 git > /dev/null 2>&1
        ;;
    alpine)
        echo "Installing dependencies..."
        apk update > /dev/null 2>&1
        apk add python3 git > /dev/null 2>&1
        ;;
    *)
        if [[ "$OS_LIKE" == *"debian"* ]]; then
            apt-get update && apt-get install -y python3 git > /dev/null 2>&1
        elif [[ "$OS_LIKE" == *"rhel"* || "$OS_LIKE" == *"fedora"* ]]; then
            dnf install -y python3 git > /dev/null 2>&1
        elif [[ "$OS_LIKE" == *"arch"* ]]; then
            pacman -Sy --noconfirm python git > /dev/null 2>&1
        else
            echo "Unsupported Linux distribution: $OS"
            exit 1
        fi
        ;;
esac

echo "Packages (python, git) installed."
echo "Cloning repository (https://github.com/Mark1-codex/Crab.git)..."
git clone https://github.com/Mark1-codex/Crab.git > /dev/null 2>&1
echo "Creating virtual environment and installing python packages..."
cd Crab
python -m venv .venv > /dev/null 2>&1
.venv/bin/pip install rich keyboard pyinstaller > /dev/null 2>&1
echo "Packaging file manager into standalone executable (may take time on low-end hardware)..."
.venv/bin/pyinstaller --onefile main.py > /dev/null 2>&1
echo "Moving the executable into /usr/bin/ folder for easy access..."
sudo mv dist/main /usr/bin/crab-bin 
sudo chmod +x /usr/bin/crab-bin
echo "Making scripts..."
cat << 'EOF' | sudo tee /usr/bin/crab > /dev/null
#!/bin/bash
sudo /usr/bin/crab-bin
EOF
cat << 'EOF' | sudo tee /usr/bin/crab-uninstaller.sh > /dev/null
#!/bin/bash
echo "Uninstalling crab..."

if [ "$EUID" -ne 0 ]; then
  echo "Please run as root or using sudo."
  exit 1
fi

sudo rm /usr/bin/crab
sudo rm /usr/bin/crab-bin

EOF
sudo chmod +x /usr/bin/crab
sudo chmod +x /usr/bin/crab
echo "Cleaning up..."
cd ..
sudo rm -rf Crab
echo "Install complete!"
