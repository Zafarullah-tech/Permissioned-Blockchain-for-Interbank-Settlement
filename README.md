Permissioned Blockchain for Interbank Settlement (PBL-IBS)
📌 Overview

PBL-IBS is a permissioned blockchain-based interbank settlement system developed as a Software Engineering ,Data strcture,Information Security PBL project.
The system provides a secure, immutable, and auditable ledger for recording and settling financial transactions between authorized commercial banks under a central authority.

This project demonstrates real-world application of:

Blockchain fundamentals

Cryptography (RSA, AES, SHA-256)

Secure transaction processing

Role-based access control

Software Engineering design & UML modeling

🎯 Objectives

Replace slow traditional settlement with secure blockchain architecture

Ensure transaction confidentiality, integrity, and non-repudiation

Provide authority-controlled validation

Enable tamper detection and full chain verification

Demonstrate practical blockchain implementation using Python & Flask

🏗️ System Architecture
User Roles

Authority Node (Central Bank)

Registers commercial banks

Validates and signs blocks

Verifies blockchain integrity

Views complete ledger

Bank Users (Commercial Banks)

Submit signed & encrypted transactions

View blockchain records

🔐 Security Mechanisms

RSA Digital Signatures → authenticity & non-repudiation

AES Encryption → transaction confidentiality

SHA-256 Hashing → block integrity & tamper detection

Role-Based Access Control → authority-only validation

Password Hashing & Session Security → secure authentication

⚙️ Functional Features

User authentication & authorization

Authority-controlled bank registration

Secure transaction submission & pooling

Block creation, validation, and digital signing

Persistent blockchain storage

Full chain verification & tamper detection

Web interface for interaction

📊 Non-Functional Highlights

Handles 10+ transactions/sec

Block validation within ≤5 seconds

Chain verification within ≤1 minute (100 blocks)

High availability with ≤0.1% downtime/month

🧪 Test Cases Covered

Successful bank login

Unauthorized registration prevention

Transaction signing, encryption, and pooling

Authority block validation & chain update

Tamper detection on modified block data

🛠️ Technologies Used

Python

Flask Web Framework

PyCryptodome

Blockchain Data Structures

UML Diagrams (Draw.io)

▶️ How to Run
git clone https://github.com/your-username/PBL-IBS.git
cd PBL-IBS
pip install -r requirements.txt
python app.py


Open in browser:

http://127.0.0.1:5000

👨‍💻 Team

Zafarullah Khan

Ebadurahman Azmi

Rao Junaid

Supervisor: Dr. Sundas
University: National University of Technology (NUTECH), Islamabad

📚 Academic Purpose

This project is developed for educational and research purposes to demonstrate:

Secure blockchain-based financial systems

Software Engineering SRS implementation

Applied cryptography in distributed systems

⭐ Support

If you find this project useful, please star the repository and share feedback.
