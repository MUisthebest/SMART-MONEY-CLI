---
name: cli-anything-smartmoney
description: SmartMoney CLI tool for managing personal finances, transactions, projects, budgets, income, and expense tracking with analytics and team collaboration features.
entry: bin/cli-anything-smartmoney.cmd
version: 1.0.0
---

# SmartMoney CLI — Complete Reference

## Overview

SmartMoney integrates with Claude via two interfaces:

1. **MCP Server** (`mcp_server/server.py`) — recommended for Claude Desktop. Claude calls MCP tools directly (login uses OAuth 2.0 Device Flow via browser).
2. **CLI Tool** (`cli-anything-smartmoney`) — command-line interface with email/password login, documented below.

---

## Authentication

### Login (email/password)

```bash
cli-anything-smartmoney login --email <email> --password <password>
```

Example:
```bash
cli-anything-smartmoney login --email user@example.com --password mypassword
```

---

### Register

```bash
cli-anything-smartmoney register \
  --fullname <fullname> \
  --email <email> \
  --password <password> \
  [--avatar <image_path>]
```

Example:
```bash
cli-anything-smartmoney register \
  --fullname "John Doe" \
  --email john@example.com \
  --password secure123 \
  --avatar ./avatar.jpg
```

---

### Logout

```bash
cli-anything-smartmoney logout
```

---

### Verify Email

```bash
cli-anything-smartmoney verify-email --email <email> --otp <otp>
```

---

### Forgot Password

```bash
cli-anything-smartmoney forgot --email <email>
```

---

### Verify OTP (Password Reset)

```bash
cli-anything-smartmoney verify-otp --email <email> --otp <otp>
```

---

### Reset Password

```bash
cli-anything-smartmoney reset-password \
  --new-password <new_password> \
  --reset-token <token>
```

---

### Google Login

```bash
cli-anything-smartmoney google-login --id-token <google_id_token>
```

---

## Profile Management

### Get Profile

```bash
cli-anything-smartmoney profile
```

---

### Update Profile

```bash
cli-anything-smartmoney update-profile \
  [--fullname <fullname>] \
  [--phone <phone>] \
  [--avatar <image_path>]
```

Examples:
```bash
cli-anything-smartmoney update-profile --avatar ./new_avatar.jpg
cli-anything-smartmoney update-profile --fullname "Jane Doe" --phone 0988888888
```

---

## Notification Management

```bash
cli-anything-smartmoney notification enable
cli-anything-smartmoney notification disable
cli-anything-smartmoney notification status
```

---

## Transaction Management

### Add Transaction

```bash
cli-anything-smartmoney transaction add \
  --amount <amount> \
  --category <category> \
  --type <INCOME|EXPENSE> \
  --description <description>
```

Valid categories: `FOOD` `CLOTHING` `UTILITIES` `TRANSPORTATION` `ENTERTAINMENT` `HEALTH` `SHOPPING` `EDUCATION` `OTHER`

Examples:
```bash
# Expense
cli-anything-smartmoney transaction add \
  --amount 50000 \
  --category FOOD \
  --type EXPENSE \
  --description "lunch"

# Income
cli-anything-smartmoney transaction add \
  --amount 10000000 \
  --category OTHER \
  --type INCOME \
  --description "monthly salary"
```

---

### List Transactions

```bash
cli-anything-smartmoney transaction list \
  [--page <page>] \
  [--size <size>] \
  [--category <category>] \
  [--type <INCOME|EXPENSE>]
```

Example:
```bash
cli-anything-smartmoney transaction list --page 0 --size 20 --category FOOD
```

---

### Get Transaction Detail

```bash
cli-anything-smartmoney transaction detail --id <transaction_id>
```

---

### Update Transaction

```bash
cli-anything-smartmoney transaction update \
  --id <transaction_id> \
  [--amount <amount>] \
  [--category <category>] \
  [--type <INCOME|EXPENSE>] \
  [--description <description>]
```

---

### Delete Transaction

```bash
cli-anything-smartmoney transaction delete --id <transaction_id>
```

---

### Transaction Analytics

```bash
cli-anything-smartmoney transaction analytics \
  --year <year> \
  [--month <month>]
```

Example:
```bash
cli-anything-smartmoney transaction analytics --year 2026 --month 5
```

---

## Project Management

### Create Project

```bash
cli-anything-smartmoney project create \
  --name <name> \
  --target-amount <amount> \
  --deadline <YYYY-MM-DD> \
  [--type PERSONAL] \
  [--description <description>] \
  [--priority <LOW|MEDIUM|HIGH>] \
  [--currency <code>]
```

Constraints:
- Maximum 3 active projects
- Each active project must have a unique priority
- Deadline: today up to 60 months ahead
- User income must be set before creating a project

Example:
```bash
cli-anything-smartmoney project create \
  --name "Vacation Fund" \
  --target-amount 5000000 \
  --deadline "2026-12-31" \
  --priority HIGH
```

---

### List Projects

```bash
cli-anything-smartmoney project list
```

---

### Get Project Details

```bash
cli-anything-smartmoney project detail --id <project_id>
```

---

### Update Project

```bash
cli-anything-smartmoney project update \
  --id <project_id> \
  [--name <name>] \
  [--description <description>] \
  [--target-amount <amount>] \
  [--deadline <YYYY-MM-DD>] \
  [--priority <LOW|MEDIUM|HIGH>]
```

---

### Delete Project

```bash
cli-anything-smartmoney project delete --id <project_id>
```

---

## Project Contributions

### Add Contribution

```bash
cli-anything-smartmoney project contribution add \
  --project-id <project_id> \
  --amount <amount> \
  [--note <note>]
```

Example:
```bash
cli-anything-smartmoney project contribution add \
  --project-id "proj_123" \
  --amount 500000 \
  --note "Monthly savings"
```

---

### List Contributions

```bash
cli-anything-smartmoney project contribution list --project-id <project_id>
```

---

### Get Contribution Summary

```bash
cli-anything-smartmoney project contribution summary --project-id <project_id>
```

---

## Project Members

### Invite Member

```bash
cli-anything-smartmoney project member invite \
  --project-id <project_id> \
  --email <email>
```

---

### Accept Invite

```bash
cli-anything-smartmoney project member accept --project-id <project_id>
```

---

### Remove Member

```bash
cli-anything-smartmoney project member remove \
  --project-id <project_id> \
  --user-id <user_id>
```

---

## Project Tracking

### Create Tracking Record

```bash
cli-anything-smartmoney project tracking create \
  --project-id <project_id> \
  --money-saved <amount> \
  --current-month <month>
```

---

### Get Tracking Record

```bash
cli-anything-smartmoney project tracking get --project-id <project_id>
```

---

### Update Tracking Record

```bash
cli-anything-smartmoney project tracking update \
  --project-id <project_id> \
  [--money-saved <amount>] \
  [--current-month <month>]
```

---

### Delete Tracking Record

```bash
cli-anything-smartmoney project tracking delete --project-id <project_id>
```

---

### Get Project History

```bash
cli-anything-smartmoney project tracking history --project-id <project_id>
```

---

## Features

- Authentication — email/password, Google login, secure JWT token storage
- Profile Management — update name, phone, avatar
- Transaction Tracking — add, update, delete, filter, analyze
- Financial Analytics — spending breakdown by category and time period
- Project Management — create and manage savings goals
- Team Collaboration — invite members, share projects
- Progress Tracking — monitor savings milestones
- Notifications — enable/disable preferences

---

## Configuration

Create `.env` in the project root:

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

---

## Behavior Rules

- Automatically infer category from context (e.g., meals → `FOOD`, commute → `TRANSPORTATION`, salary → `OTHER` with type `INCOME`)
- Token is stored locally after login — no need to log in again until it expires
- Date format: `YYYY-MM-DD` (ISO 8601)
- Currency amounts are integers (e.g., `50000` for 50,000 VND)

---

## Complete Workflow Example

```bash
# Register and verify
cli-anything-smartmoney register --fullname "John Doe" --email john@example.com --password secure123
cli-anything-smartmoney verify-email --email john@example.com --otp 123456

# Login
cli-anything-smartmoney login --email john@example.com --password secure123

# View profile
cli-anything-smartmoney profile

# Add a transaction
cli-anything-smartmoney transaction add \
  --amount 1000000 \
  --category OTHER \
  --type INCOME \
  --description "Monthly salary"

# Create a savings project
cli-anything-smartmoney project create \
  --name "New Car" \
  --target-amount 50000000 \
  --deadline "2027-06-30" \
  --priority HIGH

# Add contribution to project
cli-anything-smartmoney project contribution add \
  --project-id "proj_123" \
  --amount 500000

# View analytics
cli-anything-smartmoney transaction analytics --year 2026

# Logout
cli-anything-smartmoney logout
```
