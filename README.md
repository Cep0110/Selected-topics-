# Aksumora University Student Portal

A secure web-based student portal developed for Aksumora University as part of the **Computer System Security (SWEG5105)** course.

The project combines a React frontend, Python Flask REST API, SQLite database, and multiple security mechanisms to support secure authentication, access control, academic information management, and security monitoring.

## 1. Project Overview

The Aksumora University Student Portal is designed to provide students and university staff with a secure platform for accessing academic services.

The project focuses on protecting user accounts, securing API communication, enforcing authorization policies, protecting sensitive information, and monitoring potential security threats.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Frontend development server | Vite |
| Backend | Python Flask |
| API | REST API |
| Database | SQLite |
| Password security | Argon2id |
| Authentication | JSON Web Tokens (JWT) |
| Multi-factor authentication | TOTP |
| Authorization | Role-Based Access Control (RBAC) |
| Data encryption | AES-256-GCM |
| Digital signatures | ECDSA P-256 |
| Secure communication | TLS 1.3 |
| Web application firewall | Nginx / ModSecurity |
| Intrusion detection | Snort |
| Code quality | SonarQube |
| Security testing | OWASP ZAP |
| Version control | Git and GitHub |
| Automation | GitHub Actions |

## 3. Main Security Features

### Authentication and Account Security
- Secure user authentication.
- Password protection using Argon2id.
- JWT-based authentication.
- TOTP-based multi-factor authentication for staff.

### Authorization and Access Control
- Role-Based Access Control (RBAC).
- Protection against unauthorized access to academic records.
- IDOR protection to prevent users from accessing other users' resources.

### Data Protection
- AES-256-GCM encryption.
- ECDSA P-256 digital signatures.
- TLS 1.3 secure communication configuration.
- Protection of sensitive configuration values and private keys.

### Network and Application Security
- Firewall configuration.
- Network Address Translation (NAT) and perimeter security.
- Nginx and ModSecurity configuration.
- Snort intrusion detection rules.

### Security Testing and Quality Assurance
- Automated API security tests.
- Authentication and cryptography tests.
- Postman API collection.
- SonarQube project configuration.
- GitHub Actions security workflow.

## 4. Project Structure

```text
Selected-topics-/
│
├── .github/
│   └── workflows/
│       └── security.yml
│
├── architecture/
│   ├── dfd.png
│   ├── five_whys.md
│   ├── scope.md
│   ├── security_requirements.md
│   ├── stride.md
│   └── swot.md
│
├── auth/
│   ├── app.py
│   ├── authentication.py
│   ├── database.py
│   ├── idor_demo.py
│   ├── jwt_security.py
│   ├── mfa.py
│   └── rbac.py
│
├── crypto/
│   ├── aes_encryption.py
│   ├── digital_signature.py
│   ├── generate_signing_key.py
│   ├── password_security.py
│   └── tls_config.py
│
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api.js
│   │   ├── main.jsx
│   │   └── styles.css
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
│
├── network/
│   ├── AKSUMORA.pkt
│   ├── firewall_rules.txt
│   ├── modsecurity.conf
│   ├── nginx_tls.conf
│   └── snort.rules
│
├── scripts/
│   └── load_dev_env.ps1
│
├── tests/
│   ├── postman_collection.json
│   ├── test_auth.py
│   └── test_crypto.py
│
├── .env.example
├── .gitignore
├── requirements.txt
├── reset_mfa.py
├── sonar-project.properties
└── README.md
```

## 5. Installation and Setup

### Prerequisites

Install the following software:

- Python 3
- Node.js and npm
- Git
- Visual Studio Code or another code editor

### Clone the Repository

```bash
git clone https://github.com/Cep0110/Selected-topics-.git
cd Selected-topics-
```

### Backend Setup

Create a Python virtual environment:

```powershell
python -m venv .venv
```

Activate the environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
pip install -r requirements.txt
```

Create your local environment configuration by copying the example:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and replace all example values with appropriate local development values.

Keep `.env` private. Never commit it to GitHub.

Start the Flask application using the project's configured Flask startup command.
From the project root:

```powershell
python -m auth.database --seed
python -m auth.app
```

The API will listen on `http://127.0.0.1:5000`.

### Frontend Setup

Open a second PowerShell terminal:

```powershell
cd frontend
npm install
npm run dev
```

Vite will display the local frontend development address in the terminal.

Open that address in your browser.

## 6. Environment Configuration

The project provides `.env.example` as a template.

Configuration variables include:

| Variable | Purpose |
|---|---|
| JWT_SECRET | JWT signing secret |
| DATA_KEY_B64 | Base64-encoded AES-256 key |
| SIGNING_KEY_PEM_PATH | ECDSA private key location |
| DB_PATH | SQLite database location |
| TLS_CERT | TLS certificate path |
| TLS_KEY | TLS private key path |

Generate your own secure secrets and keys for local use.

Do not use example values in production.

Never upload `.env`, private keys, certificates containing private keys, or database files containing real user information.

## 7. Testing

Run the complete Python security test suite from the project root:

```powershell
python -m unittest discover -s tests -t . -v
```

The test suite covers authentication, JWT validation, TOTP MFA, RBAC, IDOR protection,
API validation, rate limiting, audit logging, AES-256-GCM, Argon2id, ECDSA signatures,
and TLS 1.3 configuration.

Run the frontend production build:

```powershell
cd frontend
npm ci
npm run build
```

The repository also includes:

- `tests/postman_collection.json` for API testing.
- `sonar-project.properties` for SonarQube configuration.
- `.github/workflows/security.yml` for automated workflow execution.

Additional security verification can be performed using OWASP ZAP and the available network security configurations.

## 8. Network Security Configuration

The `network/` directory contains supporting network security materials:

- `AKSUMORA.pkt` — Cisco Packet Tracer network lab.
- `firewall_rules.txt` — firewall configuration rules.
- `modsecurity.conf` — ModSecurity configuration.
- `nginx_tls.conf` — Nginx TLS configuration.
- `snort.rules` — Snort intrusion detection rules.

These files support the network perimeter and security demonstration activities.

## 9. Development and Version Control

The project uses Git and GitHub for version control.

Development branches should use the corresponding Jira issue key where applicable.

Example:

```bash
git checkout -b AKSUM-8-secure-login
```

Commit changes with descriptive messages:

```bash
git add .
git commit -m "AKSUM-8: implement secure login"
git push
```

## 10. Security Considerations

- Never commit passwords, API tokens, private keys, or real environment files.
- Use strong, randomly generated secrets.
- Use HTTPS and valid TLS certificates in production.
- Apply appropriate role and permission checks to protected API endpoints.
- Validate and sanitize user input.
- Keep Python and JavaScript dependencies updated.
- Test security controls before deployment.
- Do not use real student records in demonstrations or development environments.

## 11. Academic Information

**Project:** Aksumora University Student Portal
**Course:** Computer System Security (SWEG5105)
**Submitted to:** Dr. Girma Neshir

## 12. Project Goal

The goal of this project is to demonstrate the practical application of computer system security principles in a university student portal through secure authentication, authorization, cryptography, network protection, and security testing.
