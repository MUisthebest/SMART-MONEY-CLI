---
name: cli-anything-smartmoney
description: Use this skill to manage Smart Money transactions via CLI such as login, add expense, and view transactions.
---

# CLI-Anything SmartMoney

## When to Use

Use this tool when the user wants to:
- Add an expense or income
- Track spending
- View transaction history

## Commands

### Login
cli-anything-smartmoney login --email <email> --password <password>

### Add Transaction
cli-anything-smartmoney transaction add --amount <amount> --category <category> --type <EXPENSE|INCOME> --description <description>

### List Transactions
cli-anything-smartmoney transaction list

## Examples

User: ăn trưa 50k  
→ cli-anything-smartmoney transaction add --amount 50000 --category FOOD --type EXPENSE --description "ăn trưa"

User: nhận lương 10 triệu  
→ cli-anything-smartmoney transaction add --amount 10000000 --category SALARY --type INCOME --description "lương"

User: xem giao dịch  
→ cli-anything-smartmoney transaction list