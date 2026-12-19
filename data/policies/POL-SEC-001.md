# POL-SEC-001: Information Security and Access Control

Document ID: POL-SEC-001
Owner: Information Security
Classification: Internal
Effective date: 2026-01-15
Review cycle: Annual

## Purpose

This policy sets access-control, authentication, logging, and incident-response requirements for systems that store or process Northbridge Community Bank customer and bank data.

## Least privilege

Access is granted according to least privilege and job role. Privileged access requires manager approval and Information Security review. Access is removed within 24 hours of termination or role change. Shared accounts are prohibited.

## Authentication

Workforce systems require multi-factor authentication. Passwords must be at least 14 characters and must not be reused across the last 10 passwords. Customer digital banking requires multi-factor authentication for login from a new device and for high-risk actions such as adding a wire beneficiary.

## Encryption

Customer NPI is encrypted in transit with TLS 1.2 or higher and at rest with AES-256. Encryption keys are stored in the bank key-management service. Portable media containing NPI is prohibited unless encrypted and approved.

## Logging and monitoring

Production systems emit structured audit logs for authentication, authorization failures, data exports, and administrative changes. Logs are retained for 18 months in the central logging platform and are protected from alteration. Security alerts are triaged within one hour during business operations.

## Vulnerability and change management

Critical vulnerabilities are remediated within 15 days. Production changes follow the change-advisory process. Emergency changes are documented after the fact within one business day.

## Incident response

Suspected security incidents are reported to the Security Operations Center immediately. The incident commander coordinates containment, evidence preservation, and notification. Confirmed incidents involving customer NPI follow POL-PRIV-001 notification rules.

## Vendor access

Vendors receive time-bound access through the vendor portal. Vendor activity is logged. Vendors must not download customer data to unmanaged devices.
