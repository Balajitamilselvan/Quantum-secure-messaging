# Quantum Secure Messaging

A hybrid Post-Quantum Cryptography (PQC) and Quantum Key Distribution (QKD) messaging simulation. This project demonstrates how quantum mechanics can be used to exchange secure encryption keys (BB84 protocol) and combines them with classical post-quantum algorithms for defense-in-depth secure communication.

## Features

- **BB84 Protocol Simulation**: Simulates Quantum Key Distribution including Qubit visualization (conceptually), Sifting, QBER calculation, and Privacy Amplification.
- **Network Simulation**: Simulate fiber optic attenuation and its effect on Quantum Bit Error Rate (QBER).
- **Hybrid Security**: Combines QKD keys with Post-Quantum Cryptography (PQC) shared secrets.
- **Intrusion Detection**: Detects eavesdroppers (Eve) on the quantum channel.
- **Standardized CLI**: Unified entry point for Alice, Bob, and Simulation modes.

## Project Status: Validated Architecture + Functional Prototype

This project serves as a **functional prototype** designed to validate the **hybrid security architecture** proposed in the research paper. It prioritizes architectural correctness and system integration over component-level mathematical exhaustiveness.

**Design Choices & scope:**

| Component          | Paper Concept                                                  | Prototype Implementation (Current)                     | Reasoning                                                                                                                          |
| ------------------ | -------------------------------------------------------------- | ------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- |
| **QBER Detection** | Mathematically rich, statistical analysis (Hypothesis Testing) | **Adaptive Thresholding** (Weighted Moving Average)    | Optimized for low-latency realtime decision making in a web environment.                                                           |
| **PQC Layer**      | Specific Algorithms (Kyber/Dilithium)                          | **Architectural Interface** (Simulation Adapter)       | Validates the _Hybrid Key Derivation_ workflow (`SHA256(QKD\|\|PQC)`) without binding to specific, rapidly changing PQC libraries. |
| **Noise Model**    | Time-dependent hardware noise (Thermal/Drift)                  | **Baseline Channel Model** (Attenuation + Dark Counts) | Provides a clean baseline for testing protocol logic; hardware noise is environment-dependent.                                     |

This approach allows for the validation of the **Defense-in-Depth** strategy and **Intrusion Detection Response** systems while remaining hardware-agnostic.

## Installation

1. Clone the repository.
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   ```
3. Install dependencies (None currently required beyond standard library, but check `requirements.txt` if added).

## Usage

The project is controlled via `main.py`.

### 1. Run Alice and Bob (Locally)

Open two terminals.

**Terminal 1 (Bob - Server):**

```bash
python main.py bob
```

**Terminal 2 (Alice - Client):**

```bash
python main.py alice
```

Alice will connect to Bob, perform the QKD handshake, exchange keys, and establish a secure session. You can then chat securely.

### 2. Run Network Simulation

Simulate QKD over a distance to see how attenuation affects the key rate and error rate.

```bash
python main.py simulation --distance 50 --qubits 1000
```

Effect: As distance increases, photon loss increases (simulated), causing higher simulated QBER (due to increased noise/dark counts relative to signal) or lower sifted key rates.

## Configuration

Settings can be adjusted in `config/settings.py`.

- `HOST`, `PORT`: Network settings.
- `DEFAULT_QUBIT_COUNT`: Number of qubits per burst.
- `SIMULATION_DISTANCE_KM`: Default distance for simulation.
- `ATTENUATION_DB_PER_KM`: Optical fiber loss (default 0.2 dB/km).

## Web Interface

Start the web-based quantum secure chat:

```bash
python -m web.server
```

Open your browser to `http://localhost:8000` to access the chat interface.

### Features:

- **Create Room**: Initiates QKD simulation and establishes hybrid session key
- **Join Room**: Join an existing room with shared quantum-secure key
- **Encrypted Messaging**: All messages encrypted with AES-256-GCM using the hybrid key
- **Attack Simulation**: Simulate Eve eavesdropping to see QBER-based intrusion detection
- **Security Enforcement**: Chat is automatically blocked when channel is compromised

## Testing

Run the automated test suite:

```bash
python -m unittest discover tests
```

## Paper Reference

This project implements the concepts from:

**"A Web-Based Quantum-Secured Messaging System Using QKD and QBER-Driven Intrusion Detection"**

For detailed mapping between paper claims and code implementation, see [docs/PAPER_MAPPING.md](docs/PAPER_MAPPING.md).

### Key Implementations:

| Paper Concept         | Code Location                  |
| --------------------- | ------------------------------ |
| BB84 Protocol         | `qkd/bb84.py`                  |
| QBER Calculation      | `qkd/qber.py`                  |
| Adaptive Thresholding | `detection/decision_engine.py` |
| Hybrid Key Derivation | `crypto/key_manager.py`        |
| Message Encryption    | `crypto/aead.py`               |
| Security Enforcement  | `web/websocket.py`             |

## Architecture

- **app/**: Application logic (Alice/Bob CLI clients).
- **crypto/**: Hybrid cryptography (AES-GCM, key derivation).
- **qkd/**: Quantum Key Distribution (BB84, Channel, Sifting, QBER).
- **detection/**: Intrusion detection (Adaptive QBER thresholding).
- **web/**: Web interface (FastAPI, WebSocket, static files).
- **metrics/**: Statistics collection.
- **config/**: Project configuration.
- **docs/**: Documentation including paper-to-code mapping.

## Security Model

```
┌─────────────────────────────────────────────────────────┐
│                     Security Layers                      │
├─────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────┐   │
│  │  Layer 1: QKD (Information-Theoretic Security)   │   │
│  │  - BB84 Protocol Simulation                      │   │
│  │  - Eavesdropper detection via QBER               │   │
│  └─────────────────────────────────────────────────┘   │
│                          +                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Layer 2: PQC (Post-Quantum Algorithmic Security)│   │
│  │  - Kyber-768 Simulation                          │   │
│  │  - Lattice-based cryptography                    │   │
│  └─────────────────────────────────────────────────┘   │
│                          ↓                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │  Hybrid Session Key = SHA-256(QKD || PQC)        │   │
│  └─────────────────────────────────────────────────┘   │
│                          ↓                              │
│  ┌─────────────────────────────────────────────────┐   │
│  │  AES-256-GCM Authenticated Encryption            │   │
│  └─────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```
