/**
 * Quantum Secure Messaging - Client Application
 *
 * Features:
 * - Room creation with ID display
 * - Room joining via shared ID
 * - End-to-end encrypted messaging using AES-256-GCM
 * - Enter key to send messages
 * - Copy room ID to clipboard
 */

let ws = null;
let sessionKey = null; // CryptoKey object for AES-GCM

/* ---------- DOM READY ---------- */
document.addEventListener("DOMContentLoaded", () => {
  // Button handlers
  document.getElementById("createBtn").addEventListener("click", createRoom);
  document.getElementById("joinBtn").addEventListener("click", () => {
    const id = document.getElementById("joinInput").value.trim();
    if (!id) return alert("Enter Room ID");
    joinRoom(id);
  });
  document.getElementById("sendBtn").addEventListener("click", sendMessage);
  document.getElementById("copyRoomBtn").addEventListener("click", copyRoomId);

  // Enter key to send message
  document.getElementById("messageInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Enter key to join room
  document.getElementById("joinInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") {
      e.preventDefault();
      const id = document.getElementById("joinInput").value.trim();
      if (id) joinRoom(id);
    }
  });

  // Simulation controls
  document.getElementById("btn-rekey").addEventListener("click", () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      const dist = document.getElementById("sim-dist").value;
      ws.send(JSON.stringify({ action: "re-key", distance: dist }));
    } else {
      alert("Not connected to a room");
    }
  });

  document.getElementById("btn-attack").addEventListener("click", () => {
    if (ws && ws.readyState === WebSocket.OPEN) {
      const dist = document.getElementById("sim-dist").value;
      ws.send(JSON.stringify({ action: "re-key", distance: dist, simulate_attack: true }));
    } else {
      alert("Not connected to a room");
    }
  });
});

/* =====================================================
   CRYPTOGRAPHY FUNCTIONS
   Using AES-256-GCM (Authenticated Encryption)
   ===================================================== */

async function importSessionKey(keyBase64) {
  const keyBytes = Uint8Array.from(atob(keyBase64), (c) => c.charCodeAt(0));
  const cryptoKey = await crypto.subtle.importKey(
    "raw",
    keyBytes,
    { name: "AES-GCM", length: 256 },
    false,
    ["encrypt", "decrypt"]
  );
  console.log("[CRYPTO] Session key imported (AES-256-GCM)");
  return cryptoKey;
}

async function encryptMessage(key, plaintext) {
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const encoded = new TextEncoder().encode(plaintext);
  const ciphertext = await crypto.subtle.encrypt({ name: "AES-GCM", iv: iv }, key, encoded);
  return {
    nonce: btoa(String.fromCharCode(...iv)),
    ciphertext: btoa(String.fromCharCode(...new Uint8Array(ciphertext))),
  };
}

async function decryptMessage(key, nonceBase64, ciphertextBase64) {
  const iv = Uint8Array.from(atob(nonceBase64), (c) => c.charCodeAt(0));
  const ciphertext = Uint8Array.from(atob(ciphertextBase64), (c) => c.charCodeAt(0));
  const plaintext = await crypto.subtle.decrypt({ name: "AES-GCM", iv: iv }, key, ciphertext);
  return new TextDecoder().decode(plaintext);
}

/* ---------- WEBSOCKET ---------- */
function connect(payload) {
  if (ws && ws.readyState === WebSocket.OPEN) {
    ws.close();
  }

  ws = new WebSocket("ws://127.0.0.1:8000/ws");

  ws.onopen = () => {
    console.log("[WS] Connected");
    ws.send(JSON.stringify(payload));
  };

  ws.onmessage = async (event) => {
    let msg;
    try {
      msg = JSON.parse(event.data);
    } catch (e) {
      addMessage("peer", event.data);
      return;
    }

    switch (msg.type) {
      case "created":
        await handleRoomCreated(msg);
        break;
      case "joined":
        await handleRoomJoined(msg);
        break;
      case "status_update":
        await handleStatusUpdate(msg);
        break;
      case "encrypted_message":
        await handleEncryptedMessage(msg);
        break;
      case "message_sent":
        console.log("[MSG] Message sent (encrypted:", msg.encrypted, ")");
        break;
      case "error":
        console.error("[ERROR]", msg.msg);
        addSystemMessage("⚠️ " + msg.msg);
        break;
      default:
        // Legacy compatibility
        if (msg.status === "SAFE" || msg.status === "JOINED") {
          document.getElementById("currentRoomId").value = msg.room_id;
          updateRoomDisplay(msg.room_id);
          document.getElementById("status").innerText = msg.status;
          updateSecurity(msg.qber);
          if (msg.session_key) {
            sessionKey = await importSessionKey(msg.session_key);
          }
        } else if (msg.error) {
          alert(msg.error);
        }
    }
  };

  ws.onerror = (error) => {
    console.error("[WS ERROR]", error);
    addSystemMessage("Connection error");
  };

  ws.onclose = () => {
    console.log("[WS] Connection closed");
    sessionKey = null;
    document.getElementById("connection-status").innerText = "Disconnected";
    document.getElementById("connection-status").classList.remove("connected");
  };
}

/* ---------- MESSAGE HANDLERS ---------- */

async function handleRoomCreated(msg) {
  console.log("[ROOM] Created:", msg.room_id);

  if (msg.session_key) {
    sessionKey = await importSessionKey(msg.session_key);
  }

  // Update UI - show room ID
  document.getElementById("currentRoomId").value = msg.room_id;
  updateRoomDisplay(msg.room_id);
  updateSecurity(msg.qber);
  enableMessaging();

  // Clear empty state and show system message
  clearEmptyState();
  if (msg.key_info) {
    addSystemMessage(`🔐 ${msg.msg}`);
    addSystemMessage(`Key: ${msg.key_info.derivation} (${msg.key_info.key_length} bits)`);
  } else {
    addSystemMessage(msg.msg || `Room created: ${msg.room_id}`);
  }

  // Update connection status
  document.getElementById("connection-status").innerText = "Connected";
  document.getElementById("connection-status").classList.add("connected");
}

async function handleRoomJoined(msg) {
  console.log("[ROOM] Joined:", msg.room_id);

  if (msg.session_key) {
    sessionKey = await importSessionKey(msg.session_key);
  }

  // Update UI - show room ID
  document.getElementById("currentRoomId").value = msg.room_id;
  updateRoomDisplay(msg.room_id);
  updateSecurity(msg.qber);
  enableMessaging();

  clearEmptyState();
  addSystemMessage(`✅ Joined room: ${msg.room_id}`);

  document.getElementById("connection-status").innerText = "Connected";
  document.getElementById("connection-status").classList.add("connected");
}

async function handleStatusUpdate(msg) {
  console.log("[STATUS] Update:", msg.status, "QBER:", msg.qber);

  if (msg.session_key) {
    sessionKey = await importSessionKey(msg.session_key);
    addSystemMessage("🔄 Session key updated");
  }

  updateSecurity(msg.qber);

  if (msg.status === "UNDER_ATTACK") {
    addSystemMessage("🚨 CHANNEL COMPROMISED - Messages blocked");
  }
}

async function handleEncryptedMessage(msg) {
  if (!sessionKey) {
    console.error("[CRYPTO] No session key available");
    addSystemMessage("⚠️ Cannot decrypt: No session key");
    return;
  }

  try {
    const plaintext = await decryptMessage(sessionKey, msg.nonce, msg.ciphertext);
    console.log("[CRYPTO] Message decrypted");
    addMessage("peer", plaintext);
  } catch (err) {
    console.error("[CRYPTO] Decryption failed:", err);
    addSystemMessage("⚠️ Failed to decrypt message");
  }
}

/* ---------- ROOM CONTROLS ---------- */
function createRoom() {
  connect({ action: "create" });
}

function joinRoom(roomId) {
  connect({ action: "join", room_id: roomId });
}

/* ---------- SEND MESSAGE ---------- */
async function sendMessage() {
  if (!ws || ws.readyState !== WebSocket.OPEN) {
    alert("Not connected");
    return;
  }

  const input = document.getElementById("messageInput");
  const text = input.value.trim();
  if (!text) return;

  if (sessionKey) {
    try {
      const encrypted = await encryptMessage(sessionKey, text);
      ws.send(JSON.stringify({
        action: "message",
        nonce: encrypted.nonce,
        ciphertext: encrypted.ciphertext,
      }));
      addMessage("you", text);
      console.log("[CRYPTO] Message encrypted and sent");
    } catch (err) {
      console.error("[CRYPTO] Encryption failed:", err);
      alert("Failed to encrypt message");
      return;
    }
  } else {
    ws.send(text);
    addMessage("you", text);
  }

  input.value = "";
  input.focus();
}

/* ---------- UI HELPERS ---------- */

function updateRoomDisplay(roomId) {
  const display = document.getElementById("currentRoomDisplay");
  const copyBtn = document.getElementById("copyRoomBtn");

  if (roomId && roomId !== "") {
    display.value = roomId;
    copyBtn.disabled = false;
  } else {
    display.value = "Not Connected";
    copyBtn.disabled = true;
  }
}

async function copyRoomId() {
  const display = document.getElementById("currentRoomDisplay");
  const copyBtn = document.getElementById("copyRoomBtn");
  const roomId = display.value;

  if (!roomId || roomId === "Not Connected") return;

  try {
    await navigator.clipboard.writeText(roomId);

    // Visual feedback
    const original = copyBtn.innerText;
    copyBtn.innerText = "✓";
    copyBtn.classList.add("copied");

    setTimeout(() => {
      copyBtn.innerText = original;
      copyBtn.classList.remove("copied");
    }, 1500);

    addSystemMessage("📋 Room ID copied! Share it to let others join.");
  } catch (err) {
    console.error("Copy failed:", err);
    display.select();
    document.execCommand("copy");
    addSystemMessage("📋 Room ID copied!");
  }
}

function enableMessaging() {
  document.getElementById("messageInput").disabled = false;
  document.getElementById("sendBtn").disabled = false;
  document.getElementById("keyInfoPanel").style.display = "block";
  document.getElementById("keySource").innerText = "QKD + PQC Hybrid";
}

function clearEmptyState() {
  const chatBox = document.getElementById("chatBox");
  const emptyState = chatBox.querySelector(".empty-state");
  if (emptyState) emptyState.remove();
}

function addMessage(type, text) {
  clearEmptyState();
  const box = document.getElementById("chatBox");
  const div = document.createElement("div");
  div.className = `message ${type}`;

  const prefix = type === "you" ? "You: " : "Peer: ";
  div.innerText = "🔒 " + prefix + text;

  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function addSystemMessage(text) {
  clearEmptyState();
  const box = document.getElementById("chatBox");
  const div = document.createElement("div");
  div.className = "message system";
  div.innerText = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

function updateSecurity(qber) {
  const q = Number(qber || 0);
  document.getElementById("qber").innerText = q.toFixed(3);

  const securityEl = document.getElementById("security");
  const statusEl = document.getElementById("status");
  const overlay = document.getElementById("block-overlay");
  const input = document.getElementById("messageInput");
  const sendBtn = document.getElementById("sendBtn");

  if (q < 0.05) {
    securityEl.innerText = "SECURE";
    securityEl.className = "badge secure";
    statusEl.innerText = "Active";
    overlay.style.display = "none";
    input.disabled = false;
    sendBtn.disabled = false;
  } else if (q < 0.11) {
    securityEl.innerText = "WARNING";
    securityEl.className = "badge warning";
    statusEl.innerText = "Suspicious";
    overlay.style.display = "none";
    input.disabled = false;
    sendBtn.disabled = false;
  } else {
    securityEl.innerText = "COMPROMISED";
    securityEl.className = "badge danger";
    statusEl.innerText = "Under Attack";
    overlay.style.display = "flex";
    input.disabled = true;
    sendBtn.disabled = true;
  }
}
