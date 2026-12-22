 
# FinGraph AI — Banking Graph Schema

## 1. Overview

This document defines the initial Neo4j knowledge graph schema
for FinGraph AI.

The graph models banking customers, accounts, transactions,
merchants, and loans.

## 2. Node Labels

### Customer
- customer_id: Unique customer identifier
- name: Customer name
- date_of_birth: Date of birth
- risk_category: Customer risk classification
- created_at: Customer creation timestamp

### Account
- account_id: Unique account identifier
- account_type: Savings, Current, etc.
- currency: Account currency
- status: Active, Frozen, Closed
- balance: Current account balance

### Transaction
- transaction_id: Unique transaction identifier
- amount: Transaction amount
- currency: Transaction currency
- timestamp: Transaction timestamp
- transaction_type: Transfer, Payment, Withdrawal
- status: Success, Failed, Pending

### Merchant
- merchant_id: Unique merchant identifier
- name: Merchant name
- category: Merchant business category
- location: Merchant location

### Loan
- loan_id: Unique loan identifier
- loan_type: Personal, Home, Auto, etc.
- principal_amount: Original loan amount
- interest_rate: Annual interest rate
- status: Active, Closed, Defaulted

## 3. Relationship Types

- (Customer)-[:OWNS]->(Account)
- (Account)-[:SENT_FROM]->(Transaction)
- (Transaction)-[:RECEIVED_IN]->(Account)
- (Transaction)-[:PAID_TO]->(Merchant)
- (Customer)-[:HAS_LOAN]->(Loan)

## 4. Design Principles

1. Every entity has a unique business identifier.
2. Transactions are modeled as independent nodes.
3. Account ownership is separated from transaction flow.
4. Relationships represent meaningful banking interactions.
5. Financial amounts must include currency.
6. Sensitive customer information must not be stored in public datasets.

## 5. Future Extensions

- Device
- Branch
- Address
- FraudAlert
- Customer-to-Customer relationships
