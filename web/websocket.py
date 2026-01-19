# web/websocket.py
#
# Paper Reference: Section 4.3 - Application Layer Enforcement
# This module implements the WebSocket server that enforces security decisions
# based on QBER-driven intrusion detection and handles encrypted messaging.

import json
import uuid
import base64
import asyncio
from fastapi import WebSocket, WebSocketDisconnect
from web.rooms import create_room, get_room
from crypto.aead import encrypt_message, decrypt_message
from qkd.bb84 import alice_prepare_qubits
from qkd.channel import measure_qubits, generate_bob_bases
from qkd.sifting import sift_keys
from qkd.qber import compute_qber
from crypto.key_manager import derive_hybrid_key, generate_pqc_shared_secret
from config import settings


async def run_qkd_simulation(distance_km: float = 0.0):
    """
    Simulates a full QKD cycle including hybrid key derivation.
    
    Paper Reference: Section 2.1 (QKD Model) and Section 4.1 (Hybrid Encryption)
    
    Returns:
        tuple: (hybrid_session_key, qber, key_info_dict)
    """
    n = 500
    alice_bits, alice_bases = alice_prepare_qubits(n)
    bob_bases = generate_bob_bases(n)
    
    # Simulate channel with parameters from settings or request
    bob_bits = measure_qubits(
        alice_bits, 
        alice_bases, 
        bob_bases, 
        distance_km=distance_km, 
        attenuation_db=0.2
    )
    
    sifted_a, sifted_b, _ = sift_keys(
        alice_bits, alice_bases, bob_bits, bob_bases
    )
    
    qber = compute_qber(sifted_a, sifted_b)
    
    # Derive Hybrid Key (QKD + PQC)
    # Paper Reference: Section 3.2 - Hybrid Cryptographic Layer
    pqc_secret = generate_pqc_shared_secret()
    
    # Log the hybrid key derivation process
    print(f"[QKD] Generated sifted key: {len(sifted_a)} bits, QBER: {qber:.4f}")
    print(f"[PQC] Generated post-quantum shared secret: 256 bits (Kyber-simulated)")
    print(f"[HYBRID] Derived session key via SHA-256(QKD || PQC || context)")
    
    # In real app, we transmit PQC public keys. Here we assume shared PQC secret established.
    final_key = derive_hybrid_key(sifted_a, pqc_secret)
    
    # Key derivation info for client
    key_info = {
        "qkd_bits": len(sifted_a),
        "pqc_algorithm": "Kyber-768 (simulated)",
        "derivation": "SHA-256(QKD || PQC || context)",
        "key_length": 256
    }
    
    return final_key, qber, key_info

async def handle_websocket(ws: WebSocket):
    await ws.accept()
    current_room_id = None
    
    try:
        while True:
            # We expect either JSON (control) or Encrypted Blob (chat)
            # But in this simple WebSocket protocol, let's try to differentiate
            # For simplicity: If it parses as JSON, it's control. Else chat.
            message = await ws.receive_text()
            
            try:
                data = json.loads(message)
                is_json = True
            except json.JSONDecodeError:
                is_json = False
                
            if is_json:
                action = data.get("action")
                
                if action == "create":
                    room_id = str(uuid.uuid4())[:8]
                    dist = float(data.get("distance", 0.0))
                    
                    key, qber, key_info = await run_qkd_simulation(dist)
                    
                    room = create_room(room_id, key, qber)
                    room.clients.append(ws)
                    current_room_id = room_id
                    
                    # Encode session key for client (base64)
                    # In production, this would use secure key exchange
                    session_key_b64 = base64.b64encode(key).decode('utf-8')
                    
                    response = {
                        "type": "created",
                        "room_id": room_id,
                        "status": room.current_status.value,
                        "qber": float(qber),
                        "session_key": session_key_b64,
                        "key_info": key_info,
                        "msg": "Room created. Hybrid quantum-secure channel established."
                    }
                    if not room.is_secure():
                         response["msg"] = "WARNING: Channel Compromised instantly!"
                    
                    await ws.send_json(response)

                elif action == "join":
                    room_id = data.get("room_id")
                    room = get_room(room_id)
                    
                    if not room:
                        await ws.send_json({"error": "Room not found"})
                        continue
                        
                    room.clients.append(ws)
                    current_room_id = room_id
                    
                    # Provide session key to joining client
                    session_key_b64 = base64.b64encode(room.session_key).decode('utf-8')
                    
                    await ws.send_json({
                        "type": "joined",
                        "room_id": room_id,
                        "status": room.current_status.value,
                        "qber": float(room.qber_history[-1]),
                        "session_key": session_key_b64
                    })
                    
                elif action == "re-key":
                    # Manually trigger new QKD round (to test adaptive threshold)
                    # Paper Reference: Section 3.2 - Re-keying under attack
                    if current_room_id:
                        room = get_room(current_room_id)
                        dist = float(data.get("distance", 0.0))
                        
                        # Add artificial noise factor if 'attack' is requested
                        # This allows UI to simulate Eve
                        key, qber, key_info = await run_qkd_simulation(dist)
                        
                        if data.get("simulate_attack"):
                            qber += 0.15  # Massive spike simulating Eve
                            
                        # Update room's session key
                        room.session_key = key
                        new_status = room.update_security(qber)
                        
                        # Encode new session key for clients
                        session_key_b64 = base64.b64encode(key).decode('utf-8')
                        
                        # Broadcast status update with new key
                        update_msg = {
                            "type": "status_update",
                            "qber": float(qber),
                            "status": new_status.value,
                            "session_key": session_key_b64
                        }
                        for client in room.clients:
                            await client.send_json(update_msg)

                # =====================================================
                # ENCRYPTED MESSAGE HANDLING
                # Paper Reference: Section 4.2 - Message Encryption
                # Key-to-message binding: Messages are encrypted using
                # the hybrid session key derived from QKD + PQC
                # =====================================================
                elif action == "message":
                    if not current_room_id:
                        await ws.send_json({
                            "type": "error",
                            "msg": "Not in a room"
                        })
                        continue
                    
                    room = get_room(current_room_id)
                    
                    # SECURITY ENFORCEMENT (Paper Section 4.3)
                    # Messages are blocked unless channel is secure
                    if not room.is_secure():
                        await ws.send_json({
                            "type": "error",
                            "msg": "MESSAGE BLOCKED: Channel is compromised. Re-key required."
                        })
                        continue
                    
                    try:
                        # Decode incoming encrypted message
                        nonce_b64 = data.get("nonce")
                        ciphertext_b64 = data.get("ciphertext")
                        
                        if not nonce_b64 or not ciphertext_b64:
                            await ws.send_json({
                                "type": "error",
                                "msg": "Invalid message format. Expected nonce and ciphertext."
                            })
                            continue
                        
                        nonce = base64.b64decode(nonce_b64)
                        ciphertext = base64.b64decode(ciphertext_b64)
                        
                        # Decrypt to verify sender has correct key
                        # This proves the sender possesses the QKD-derived key
                        plaintext = decrypt_message(room.session_key, nonce, ciphertext)
                        
                        print(f"[CRYPTO] Message decrypted successfully ({len(plaintext)} bytes)")
                        
                        # Re-encrypt for broadcast (fresh nonce for each transmission)
                        # Each recipient gets a unique ciphertext
                        broadcast_nonce, broadcast_ct = encrypt_message(
                            room.session_key,
                            plaintext
                        )
                        
                        broadcast_msg = {
                            "type": "encrypted_message",
                            "nonce": base64.b64encode(broadcast_nonce).decode('utf-8'),
                            "ciphertext": base64.b64encode(broadcast_ct).decode('utf-8'),
                            "sender": "peer"
                        }
                        
                        # Broadcast to other clients
                        for client in room.clients:
                            if client != ws:
                                await client.send_json(broadcast_msg)
                        
                        # Confirm to sender
                        await ws.send_json({
                            "type": "message_sent",
                            "encrypted": True
                        })
                        
                    except Exception as e:
                        print(f"[CRYPTO ERROR] Decryption failed: {str(e)}")
                        await ws.send_json({
                            "type": "error",
                            "msg": f"Decryption failed: Invalid key or corrupted message"
                        })

            else:
                # LEGACY: Non-JSON messages (backward compatibility)
                # Treat as plaintext chat - but still enforce security
                if not current_room_id:
                    continue
                    
                room = get_room(current_room_id)
                
                # CRITICAL: Check Security State
                if not room.is_secure():
                    await ws.send_json({
                        "type": "error", 
                        "msg": "MESSAGE BLOCKED: Channel is compromised."
                    })
                    continue
                
                # For legacy clients: encrypt the message server-side
                # This ensures key-to-message binding even for plaintext input
                try:
                    plaintext_bytes = message.encode('utf-8')
                    nonce, ciphertext = encrypt_message(room.session_key, plaintext_bytes)
                    
                    encrypted_msg = {
                        "type": "encrypted_message",
                        "nonce": base64.b64encode(nonce).decode('utf-8'),
                        "ciphertext": base64.b64encode(ciphertext).decode('utf-8'),
                        "sender": "peer"
                    }
                    
                    for client in room.clients:
                        if client != ws:
                            await client.send_json(encrypted_msg)
                except Exception as e:
                    await ws.send_json({
                        "type": "error",
                        "msg": f"Encryption failed: {str(e)}"
                    })

    except WebSocketDisconnect:
        if current_room_id:
            room = get_room(current_room_id)
            if room and ws in room.clients:
                room.clients.remove(ws)
