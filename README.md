# TP-Link SG-1016DE Automated Backup Script

This script automatically backs up the configuration of a TP-Link SG-1016DE switch.

## Features
- Automatic login to switch
- Downloads configuration backup
- Saves with timestamps (keeps history)
- Maintains a `latest.cfg` for quick access

## Requirements
- Python 3.6+
- you only need "requests" library additionally
- requests library (`pip install requests`)

## Usage
1. Update the configuration in the script:
   ```python
   SWITCH_IP = "192.168.xxx.xxx" # what is the ip address of your switch
   USERNAME = "your-username" # put your username here
   PASSWORD = "your-password" # put your password here
   BACKUP_FOLDER = r"C:\Backups\SwitchConfigs" # example place
