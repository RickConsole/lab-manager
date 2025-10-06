# AWS Lab Manager

A Python CLI tool for managing AWS EC2 lab instances using tags. Quickly start, stop, and monitor your lab environments organized by the `Lab` tag.

## Features

- 🏷️ **Tag-Based Management**: Organize instances using the `Lab` tag (e.g., `Lab=ARTO`)
- 🔌 **Multiple AWS Profiles**: Support for multiple AWS profiles from `~/.aws/credentials`
- 🎨 **Color-Coded Output**: Easy-to-read status with color coding (green=running, red=stopped)
- ✅ **Safety Confirmations**: Confirmation prompts before stopping instances
- 📊 **Detailed Status**: View instance IDs, types, states, and IP addresses
- ⚡ **Bulk Operations**: Start/stop all instances in a lab with one command

## Prerequisites

- Python 3.7 or higher
- AWS credentials configured in `~/.aws/credentials`
- Appropriate IAM permissions to describe, start, and stop EC2 instances

## Installation

1. Clone or download this repository
2. Navigate to the project directory
3. Install the package:

```bash
pip install -e .
```

This will install the `lab-manager` command globally on your system.

## AWS Credentials Setup

Ensure your AWS credentials are configured in `~/.aws/credentials`:

```ini
[default]
aws_access_key_id = YOUR_ACCESS_KEY
aws_secret_access_key = YOUR_SECRET_KEY
region = us-east-1

[production]
aws_access_key_id = YOUR_PROD_ACCESS_KEY
aws_secret_access_key = YOUR_PROD_SECRET_KEY
region = us-west-2
```

## Required IAM Permissions

Your AWS user/role needs the following EC2 permissions:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "ec2:DescribeInstances",
        "ec2:StartInstances",
        "ec2:StopInstances",
        "ec2:DescribeTags"
      ],
      "Resource": "*"
    }
  ]
}
```

## Tagging Your EC2 Instances

Tag your EC2 instances with the `Lab` key and your desired lab name as the value:

- **Key**: `Lab`
- **Value**: Your lab name (e.g., `ARTO`, `Security`, `Networking`)

Example tags:
- `Lab=ARTO`
- `Lab=Security`
- `Lab=WebDev`

## Usage

### List All Labs

Display all labs with their instance counts and current states:

```bash
lab-manager list
```

Output example:
```
╒════════════╤═══════════════════╤═══════════════════════════╕
│ Lab Name   │ Total Instances   │ Status                    │
╞════════════╪═══════════════════╪═══════════════════════════╡
│ ARTO       │ 3                 │ 2 running, 1 stopped      │
├────────────┼───────────────────┼───────────────────────────┤
│ Security   │ 2                 │ 2 stopped                 │
╘════════════╧═══════════════════╧═══════════════════════════╛
```

### Check Lab Status

View detailed status of all instances in a specific lab:

```bash
lab-manager status ARTO
```

Output shows instance IDs, types, states, and IP addresses in a formatted table.

### Start a Lab

Start all stopped instances in a lab:

```bash
lab-manager start ARTO
```

This will start all instances tagged with `Lab=ARTO` that are currently stopped.

### Stop a Lab

Stop all running instances in a lab (with confirmation):

```bash
lab-manager stop ARTO
```

You'll be prompted to confirm before stopping the instances. To skip the confirmation:

```bash
lab-manager stop ARTO --force
```

### Using Different AWS Profiles

Specify a different AWS profile using the `--profile` flag:

```bash
lab-manager list --profile production
lab-manager status ARTO --profile production
lab-manager start ARTO --profile production
lab-manager stop ARTO --profile production
```

## Command Reference

### Global Options

- `--profile PROFILE`: AWS profile name from `~/.aws/credentials` (default: `default`)

### Commands

#### `list`
List all available labs with their instance counts and states.

```bash
lab-manager list [--profile PROFILE]
```

#### `status`
Show detailed status of instances in a specific lab.

```bash
lab-manager status LAB_NAME [--profile PROFILE]
```

#### `start`
Start all stopped instances in a specific lab.

```bash
lab-manager start LAB_NAME [--profile PROFILE]
```

#### `stop`
Stop all running instances in a specific lab.

```bash
lab-manager stop LAB_NAME [--profile PROFILE] [--force]
```

Options:
- `--force`: Skip confirmation prompt

## Project Structure

```
lab-manager/
├── lab_manager/
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # CLI interface with Click
│   ├── aws_client.py        # AWS EC2 client wrapper
│   └── lab_operations.py    # Lab management logic
├── setup.py                 # Package installation
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## Examples

### Example 1: Daily Lab Management

Start your ARTO lab in the morning:
```bash
lab-manager start ARTO
```

Check the status to verify all instances are running:
```bash
lab-manager status ARTO
```

Stop the lab at the end of the day:
```bash
lab-manager stop ARTO
```

### Example 2: Multi-Environment Setup

List labs in your development environment:
```bash
lab-manager list --profile dev
```

Start a specific lab in production:
```bash
lab-manager start Security --profile production
```

### Example 3: Quick Status Check

Check all labs across environments:
```bash
lab-manager list --profile dev
lab-manager list --profile staging
lab-manager list --profile production
```

## Troubleshooting

### "Profile not found" error
Ensure the profile exists in `~/.aws/credentials` and the profile name is spelled correctly.

### "No credentials found" error
Configure your AWS credentials in `~/.aws/credentials` or set environment variables.

### Permission denied errors
Verify your IAM user/role has the required EC2 permissions listed above.

### No instances found
Ensure your instances are tagged with the `Lab` key. Check the tag spelling and case sensitivity.

## Development

To install in development mode with editable source:

```bash
pip install -e .
```

Dependencies are listed in `requirements.txt`:
- boto3 (AWS SDK)
- click (CLI framework)
- tabulate (table formatting)
- colorama (colored terminal output)

## License

This project is provided as-is for personal and educational use.

## Author

Rick

## Version

0.1.0
