---
name: cli-anything-smartmoney
description: SmartMoney CLI tool for managing personal finances, transactions, projects, budgets, and expense tracking with advanced analytics and team collaboration features.
entry: bin/cli-anything-smartmoney.cmd
version: 1.0.0
---

# SmartMoney CLI - Complete Guide

## Overview

SmartMoney CLI is a comprehensive command-line tool for managing personal and team finances. It provides functionality for authentication, profile management, transaction tracking, project management with collaborative features, and financial analytics.

---

## Authentication Commands

### Login
Use to authenticate with email and password.

```bash
cli-anything-smartmoney login --email <email> --password <password>
```

Example:
```bash
cli-anything-smartmoney login --email bang@gmail.com --password 123456
```

---

### Register
Create a new SmartMoney account.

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
  --fullname "Bang Ngo" \
  --email bang@gmail.com \
  --password 123456 \
  --avatar ./avatar.jpg
```

---

### Logout
Log out and clear stored authentication token.

```bash
cli-anything-smartmoney logout
```

---

### Verify Email
Verify email address with OTP code.

```bash
cli-anything-smartmoney verify-email --email <email> --otp <otp>
```

Example:
```bash
cli-anything-smartmoney verify-email --email bang@gmail.com --otp 123456
```

---

### Forgot Password
Request password reset via email.

```bash
cli-anything-smartmoney forgot --email <email>
```

---

### Verify OTP (Password Reset)
Verify OTP during password reset flow.

```bash
cli-anything-smartmoney verify-otp --email <email> --otp <otp>
```

---

### Reset Password
Set new password using reset token.

```bash
cli-anything-smartmoney reset-password \
  --new-password <new_password> \
  --reset-token <token>
```

---

### Google Login
Authenticate using Google ID token.

```bash
cli-anything-smartmoney google-login --id-token <google_id_token>
```

---

## Profile Management

### Get Profile
View current user profile information.

```bash
cli-anything-smartmoney profile
```

---

### Update Profile
Update user profile (name, phone, avatar).

```bash
cli-anything-smartmoney update-profile \
  [--fullname <fullname>] \
  [--phone <phone>] \
  [--avatar <image_path>]
```

Examples:

Update avatar:
```bash
cli-anything-smartmoney update-profile --avatar ./new_avatar.jpg
```

Update full profile:
```bash
cli-anything-smartmoney update-profile \
  --fullname "Bang Ngo Updated" \
  --phone 0988888888 \
  --avatar ./avatar.jpg
```

---

## Notification Management

### Enable Notifications
```bash
cli-anything-smartmoney notification enable
```

### Disable Notifications
```bash
cli-anything-smartmoney notification disable
```

### Check Notification Status
```bash
cli-anything-smartmoney notification status
```

---

## Transaction Management

### Add Transaction
Create a new expense or income transaction.

```bash
cli-anything-smartmoney transaction add \
  --amount <amount> \
  --category <category> \
  --type <INCOME|EXPENSE> \
  --description <description>
```

Examples:

Add expense:
```bash
cli-anything-smartmoney transaction add \
  --amount 50000 \
  --category "FOOD" \
  --type EXPENSE \
  --description "ăn trưa"
```

Add income:
```bash
cli-anything-smartmoney transaction add \
  --amount 10000000 \
  --category "Salary" \
  --type INCOME \
  --description "lương tháng 5"
```

---

### List Transactions
Retrieve transactions with optional filtering.

```bash
cli-anything-smartmoney transaction list \
  [--page <page>] \
  [--size <size>] \
  [--category <category>] \
  [--type <INCOME|EXPENSE>]
```

Example:
```bash
cli-anything-smartmoney transaction list --page 0 --size 20 --category "Food"
```

---

### Get Transaction Detail
Retrieve details of a specific transaction.

```bash
cli-anything-smartmoney transaction detail --id <transaction_id>
```

---

### Update Transaction
Modify an existing transaction.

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
Remove a transaction.

```bash
cli-anything-smartmoney transaction delete --id <transaction_id>
```

---

### Transaction Analytics
Get financial analytics for a period.

```bash
cli-anything-smartmoney transaction analytics \
  --year <year> \
  [--month <month>]
```

Example:
```bash
cli-anything-smartmoney transaction analytics --year 2024 --month 5
```

---

## Project Management

### Create Project
Create a new savings or financial project.

```bash
cli-anything-smartmoney project create \
  --name <name> \
  --target-amount <amount> \
  --deadline <YYYY-MM-DD> \
  [--type <PERSONAL|TEAM>] \
  [--description <description>] \
  [--priority <LOW|MEDIUM|HIGH>] \
  [--currency <code>]
```

Example:
```bash
cli-anything-smartmoney project create \
  --name "Vacation Fund" \
  --target-amount 5000000 \
  --deadline "2024-12-31" \
  --type "PERSONAL" \
  --priority "HIGH"
```

---

### List Projects
View all projects.

```bash
cli-anything-smartmoney project list
```

---

### Get Project Details
Retrieve detailed information about a project.

```bash
cli-anything-smartmoney project detail --id <project_id>
```

---

### Update Project
Modify project information.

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
Remove a project.

```bash
cli-anything-smartmoney project delete --id <project_id>
```

---

## Project Contributions

### Add Contribution
Add money to a project.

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
View all contributions to a project.

```bash
cli-anything-smartmoney project contribution list --project-id <project_id>
```

---

### Get Contribution Summary
View contribution summary and statistics.

```bash
cli-anything-smartmoney project contribution summary --project-id <project_id>
```

---

## Project Members

### Invite Member
Invite someone to collaborate on a project.

```bash
cli-anything-smartmoney project member invite \
  --project-id <project_id> \
  --email <email>
```

---

### Accept Invite
Accept an invitation to join a project.

```bash
cli-anything-smartmoney project member accept --project-id <project_id>
```

---

### Remove Member
Remove a member from a project.

```bash
cli-anything-smartmoney project member remove \
  --project-id <project_id> \
  --user-id <user_id>
```

---

## Project Tracking

### Create Tracking Record
Initialize tracking for a project.

```bash
cli-anything-smartmoney project tracking create \
  --project-id <project_id> \
  --money-saved <amount> \
  --current-month <month>
```

---

### Get Tracking Record
Retrieve project tracking information.

```bash
cli-anything-smartmoney project tracking get --project-id <project_id>
```

---

### Update Tracking Record
Update project tracking data.

```bash
cli-anything-smartmoney project tracking update \
  --project-id <project_id> \
  [--money-saved <amount>] \
  [--current-month <month>]
```

---

### Delete Tracking Record
Remove tracking record for a project.

```bash
cli-anything-smartmoney project tracking delete --project-id <project_id>
```

---

### Get Project History
View project history and transactions.

```bash
cli-anything-smartmoney project tracking history --project-id <project_id>
```

---

## Features

✅ **Authentication** - Email/password, Google login, secure token storage
✅ **Profile Management** - Update profile with avatar support
✅ **Transaction Tracking** - Add, update, delete, analyze transactions
✅ **Financial Analytics** - Spending insights by category and time
✅ **Project Management** - Create and manage savings projects
✅ **Team Collaboration** - Invite members, share projects
✅ **Progress Tracking** - Monitor savings goals
✅ **Notifications** - Notification preferences

---

## Configuration

Create `.env` file in project root:

```env
BASE_URL=http://localhost:8080
DEBUG=false
```

---

## Behavior Rules

* Use Vietnamese language when user speaks Vietnamese
* Automatically infer category and transaction type when possible
* Use FOOD category for meals by default
* Use SALARY category for salary/income
* Store JWT tokens locally after login automatically
* Support file uploads for avatar with multipart/form-data

---

## Complete Workflow Example

```bash
# Register
cli-anything-smartmoney register \
  --fullname "John Doe" \
  --email john@example.com \
  --password secure123

# Verify email
cli-anything-smartmoney verify-email \
  --email john@example.com \
  --otp 123456

# Login
cli-anything-smartmoney login --email john@example.com --password secure123

# View profile
cli-anything-smartmoney profile

# Create project
cli-anything-smartmoney project create \
  --name "New Car" \
  --target-amount 50000000 \
  --deadline "2025-12-31"

# Add transaction
cli-anything-smartmoney transaction add \
  --amount 1000000 \
  --category "Salary" \
  --type INCOME \
  --description "Monthly salary"

# Add contribution to project
cli-anything-smartmoney project contribution add \
  --project-id "proj_123" \
  --amount 500000

# View analytics
cli-anything-smartmoney transaction analytics --year 2024

# Logout
cli-anything-smartmoney logout
```

