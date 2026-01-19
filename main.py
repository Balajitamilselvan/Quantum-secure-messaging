# uvicorn web.server:app --reload
import sys
import argparse
from app import alice_client, bob_server
from config import settings
from qkd.bb84 import alice_prepare_qubits
from qkd.channel import generate_bob_bases, measure_qubits
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from metrics.stats import metrics

def run_simulation(distance: float, count: int):
    """
    Runs a standalone simulation of QKD with attenuation.
    """
    print(f"\n🚀 STARTING QKD SIMULATION")
    print(f"   Distance: {distance} km")
    print(f"   Qubits:   {count}")
    print(f"   Attenuation: {settings.ATTENUATION_DB_PER_KM} dB/km\n")

    # 1. Alice prepares qubits
    alice_bits, alice_bases = alice_prepare_qubits(count)
    
    # 2. Bob prepares bases
    bob_bases = generate_bob_bases(count)
    
    # 3. Transmission (Channel with Attenuation)
    bob_bits = measure_qubits(
        alice_bits, 
        alice_bases, 
        bob_bases, 
        distance_km=distance,
        attenuation_db=settings.ATTENUATION_DB_PER_KM
    )
    
    # 4. Sifting
    sifted_a, sifted_b, _ = sift_keys(
         alice_bits, alice_bases, bob_bits, bob_bases
    )
    
    # 5. QBER Calculation
    qber = compute_qber(sifted_a, sifted_b)
    
    # 6. Log Stats
    status = "SAFE" if qber < settings.MAX_SAFE_QBER else "UNSECURE"
    metrics.log_session(count, len(sifted_a), len(sifted_a)//2, qber, status)

def main():
    parser = argparse.ArgumentParser(description="Quantum Secure Messaging CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Command: alice
    subparsers.add_parser("alice", help="Start Alice client")

    # Command: bob
    subparsers.add_parser("bob", help="Start Bob server")

    # Command: web
    subparsers.add_parser("web", help="Start Web UI Server")

    # Command: simulation
    sim_parser = subparsers.add_parser("simulation", help="Run QKD network simulation")
    sim_parser.add_argument("--distance", type=float, default=settings.SIMULATION_DISTANCE_KM, help="Distance in km")
    sim_parser.add_argument("--qubits", type=int, default=settings.DEFAULT_QUBIT_COUNT, help="Number of qubits")

    args = parser.parse_args()

    if args.command == "alice":
        alice_client.main()
    elif args.command == "bob":
        bob_server.main()
    elif args.command == "web":
        import uvicorn
        print(f"🌍 Starting Web Server on http://{settings.HOST}:5000")
        uvicorn.run("web.server:app", host="0.0.0.0", port=5000, reload=False)
    elif args.command == "simulation":
        run_simulation(args.distance, args.qubits)
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
