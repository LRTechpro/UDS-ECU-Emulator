# UDS ECU Emulator - Vehicle Cybersecurity Demonstration

A practical demonstration of **Unified Diagnostic Services (UDS)** security vulnerabilities in automotive systems, showcasing how weak seed-key authentication schemes can be exploited over a CAN bus.

## 🎯 Project Overview

This project implements a complete UDS security access scenario using Python and a virtual CAN bus (SocketCAN). It consists of two components:

- **ECU Emulator** (`ecu_emulator.py`) - Simulates an Electronic Control Unit that implements UDS security access with a weak XOR-based seed-key algorithm
- **Attacker Script** (`attacker_unlock.py`) - Demonstrates how an adversary can exploit the weak cryptographic implementation to gain unauthorized security access

This project is designed as an **educational tool** for understanding automotive cybersecurity vulnerabilities and serves as a portfolio piece for cybersecurity roles in the automotive industry.

## 🚗 How It Works

### UDS Services Implemented

| Service ID | Subfunction | Description |
|------------|-------------|-------------|
| `0x10` | - | Diagnostic Session Control - Initiates diagnostic session |
| `0x27` | `0x01` | Security Access - Request Seed |
| `0x27` | `0x02` | Security Access - Send Key |

### CAN Bus Configuration

- **ECU RX ID**: `0x7DF` (Standard UDS diagnostic request ID)
- **ECU TX ID**: `0x7E8` (ECU response ID)
- **Interface**: `vcan0` (Virtual CAN interface)

### Attack Methodology

1. **Seed Request**: Attacker sends a Security Access Request Seed message (`0x27 0x01`)
2. **Seed Response**: ECU generates and transmits a 32-bit random seed
3. **Key Calculation**: Attacker observes the seed and calculates the key using the weak algorithm: `key = seed XOR 0xA5A5A5A5`
4. **Key Submission**: Attacker sends the calculated key (`0x27 0x02`)
5. **Access Granted**: ECU validates the key and grants security access

**Vulnerability**: The seed-key algorithm uses a simple XOR operation with a hardcoded secret, which can be reverse-engineered through observation or static analysis.

## 🛠️ Setup Instructions

### Prerequisites

- Linux operating system (tested on Ubuntu/Debian)
- Python 3.7 or higher
- Root/sudo access for CAN interface setup

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd UDS-ECU-Emulator
```

### 2. Create Virtual Environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Virtual CAN Interface

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set up vcan0
```

Verify the interface is active:

```bash
ip link show vcan0
```

## 🚀 Running the Demonstration

You'll need **three terminal windows** for the complete demonstration:

### Terminal 1: Monitor CAN Traffic

```bash
candump vcan0
```

This displays all CAN messages in real-time.

### Terminal 2: Start the ECU Emulator

```bash
cd ~/UDS-ECU-Emulator
source venv/bin/activate
python3 ecu_emulator.py
```

**Expected Output:**
```
🚗 ECU Emulator Active
Listening on 0x7DF, Responding on 0x7E8

[ECU] → Generated Seed: A1BC56F0
[ECU] Key Received: 0497F35A
🔓 [ECU] Security Unlock SUCCESS!
```

### Terminal 3: Run the Attacker Script

```bash
cd ~/UDS-ECU-Emulator
source venv/bin/activate
python3 attacker_unlock.py
```

**Expected Output:**
```
[Attacker] Connected to CAN bus
[Attacker] → Requesting Seed
[Attacker] ← Seed: A1BC56F0
[Attacker] → Key: 0497F35A
[Attacker] → Sending Key
🎉 [Attacker] ECU Unlock Success!
```

### Terminal 1: CAN Traffic Analysis

You should see the complete message exchange:

```
vcan0  7DF   [8]  02 27 01 00 00 00 00 00        # Seed request
vcan0  7E8   [6]  67 01 A1 BC 56 F0              # Seed response
vcan0  7DF   [8]  06 27 02 04 97 F3 5A 00        # Key submission
vcan0  7E8   [8]  67 02 00 00 00 00 00 00        # Access granted
```

## 📊 Example Console Output

### ECU Emulator Console

```
🚗 ECU Emulator Active
Listening on 0x7DF, Responding on 0x7E8

[ECU] → Generated Seed: E750BCA3
[ECU] Key Received: 42F51906
🔓 [ECU] Security Unlock SUCCESS!
```

### Attacker Console

```
[Attacker] Connected to CAN bus
[Attacker] → Requesting Seed
[Attacker] ← Seed: E750BCA3
[Attacker] → Key: 42F51906
[Attacker] → Sending Key
🎉 [Attacker] ECU Unlock Success!
```

### CAN Bus Monitor (candump)

```
vcan0  7DF   [8]  02 27 01 00 00 00 00 00
vcan0  7E8   [6]  67 01 E7 50 BC A3
vcan0  7DF   [8]  06 27 02 42 F5 19 06 00
vcan0  7E8   [8]  67 02 00 00 00 00 00 00
```

## 🎓 Talking Points for Interviews

This project demonstrates several key competencies relevant to automotive cybersecurity roles:

### 1. **Understanding of UDS Protocol**
- Implemented ISO 14229 Unified Diagnostic Services
- Demonstrated knowledge of diagnostic session management and security access flows
- Practical experience with CAN bus communication and message formatting

### 2. **Identification of Cryptographic Weaknesses**
- Recognized that XOR-based seed-key algorithms provide minimal security
- Demonstrated how hardcoded secrets can be reverse-engineered
- Showed the importance of proper cryptographic primitives in embedded systems

### 3. **Relevance to ISO/SAE 21434 (Cybersecurity Engineering)**
- **Threat Analysis**: Identified unauthorized access as a critical threat vector
- **Risk Assessment**: Demonstrated how weak authentication enables privilege escalation
- **Vulnerability Management**: Showed practical exploitation of implementation flaws
- **Security by Design**: This project illustrates why modern vehicles require cryptographic libraries (e.g., AUTOSAR SecOC, HSM-backed operations)

### 4. **Secure Development Recommendations**
Based on this demonstration, production ECUs should implement:
- **Challenge-response protocols** using asymmetric cryptography (RSA, ECC)
- **Hardware Security Modules (HSM)** for key storage and cryptographic operations
- **Secure boot and attestation** to prevent firmware tampering
- **Rate limiting and lockout mechanisms** to prevent brute-force attacks
- **Secure diagnostic access** with role-based authentication (RBAC)

### 5. **Industry Standards Knowledge**
- **ISO 14229** (UDS protocol specification)
- **ISO/SAE 21434** (Road vehicles - Cybersecurity engineering)
- **UNECE WP.29 R155** (Cybersecurity and software update regulations)
- **AUTOSAR Secure Onboard Communication (SecOC)**

### 6. **Practical Security Testing Skills**
- Penetration testing methodology for automotive systems
- CAN bus protocol analysis and reverse engineering
- Python scripting for security research and tool development
- Understanding of attack surfaces in connected vehicles

## ⚠️ Legal and Ethical Disclaimer

**FOR EDUCATIONAL PURPOSES ONLY**

This project is intended solely for:
- Learning about automotive cybersecurity
- Academic research and training
- Demonstrating vulnerabilities in a controlled environment
- Portfolio development for cybersecurity careers

**DO NOT:**
- Use these techniques on real vehicles without explicit authorization
- Apply this knowledge to bypass security on production systems
- Violate any applicable laws or regulations (e.g., CFAA, DMCA)
- Compromise the safety or security of vehicle occupants

Unauthorized access to vehicle systems is illegal and potentially dangerous. Always obtain proper authorization before conducting security research on automotive systems.

## 🔒 Security Best Practices

For production ECUs, replace the weak XOR algorithm with:

1. **HMAC-SHA256** or **AES-CMAC** for key derivation
2. **Elliptic Curve Cryptography (ECC)** for challenge-response
3. **Hardware-backed key storage** using Trusted Platform Modules (TPM) or HSM
4. **Secure channels** (e.g., TLS for diagnostic sessions)
5. **Multi-factor authentication** for critical operations
6. **Audit logging** of all security access attempts

## 📚 Additional Resources

- [ISO 14229-1: UDS Specification](https://www.iso.org/standard/72439.html)
- [ISO/SAE 21434: Cybersecurity Engineering](https://www.iso.org/standard/70918.html)
- [UNECE WP.29 Regulations](https://unece.org/transport/vehicle-regulations)
- [NHTSA Cybersecurity Best Practices](https://www.nhtsa.gov/vehicle-cybersecurity)
- [AUTOSAR SecOC Specification](https://www.autosar.org/)

## 🤝 Contributing

This is an educational project. If you have suggestions for improvements or additional attack scenarios, feel free to open an issue or submit a pull request.

## 📄 License

This project is released under the MIT License for educational purposes.

## 👤 Author

Created as a portfolio demonstration of automotive cybersecurity knowledge and practical security research skills.

---

**Keywords**: Automotive Cybersecurity, UDS, CAN Bus, ISO 14229, ISO 21434, Vehicle Security, Penetration Testing, Python, SocketCAN, Ethical Hacking
