#!/bin/bash
# Main installation script - installs all dependencies

# Get the directory where this script is located
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"

# Run the install dependencies script
"$SCRIPT_DIR/utils/install_dependencies.sh"

