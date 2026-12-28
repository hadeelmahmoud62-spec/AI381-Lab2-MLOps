# Data Drift Report

## Objective
Monitor changes in incoming customer data compared with the training dataset.

## Features Monitored
- tenure_months
- monthly_fee
- contract
- internet_service
- support_calls

## Monitoring Method
Evidently AI can be used to compare reference training data
with current production data.

## Expected Indicators
- Feature distribution changes.
- Missing values.
- New or unexpected categorical values.
- Changes in prediction distribution.

## Status
This document describes the monitoring plan.
An actual drift result must be generated using production or test data
before reporting drift as detected.
