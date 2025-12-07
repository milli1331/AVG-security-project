# agv_security_sim.py

from Crypto.PublicKey import RSA
from Crypto.Cipher import AES
from Crypto.Signature import pkcs1_15 
from Crypto.Hash import SHA256
from Crypto.Random import get_random_bytes

# --- FMS (FLEET MANAGEMENT SYSTEM) SIDE ---
print("\n--- FMS (Sender) Actions ---")
print("1. Generating Keys...")

# 1A. Generate RSA Key Pair
fms_key_pair = RSA.generate(2048)
fms_private_key = fms_key_pair
fms_public_key_AGV_HAS = fms_key_pair.publickey()

# 1B. Define AES Session Key
session_key = get_random_bytes(16)
print(f"   - AES Session Key generated: {session_key.hex()[:10]}...") 

# 2. Prepare Command and Encrypt
print("2. Encrypting Command (Confidentiality)...")
command_plaintext = b"MOVE_PALLET_01_TO_DOCK_B_COORD:X100Y250"
print(f"   - Original Command: {command_plaintext.decode()}")

cipher = AES.new(session_key, AES.MODE_EAX)
nonce = cipher.nonce 
ciphertext, tag = cipher.encrypt_and_digest(command_plaintext)

print(f"   - Encrypted Ciphertext: {ciphertext.hex()[:20]}...")

# 3. Create Digital Signature
print("3. Generating Digital Signature (Integrity & Authentication)...")
hasher = SHA256.new(ciphertext)
signer = pkcs1_15.new(fms_private_key)
signature = signer.sign(hasher)
print("   - Signature created successfully.")

# --- 4. Transmission ---
print("4. Transmitting Data to AGV...")
transmitted_data = {
    'ciphertext': ciphertext,
    'nonce': nonce,
    'tag': tag,
    'signature': signature
}
print(f"   - Data Packet Sent: [Ciphertext + Signature + Nonce + Tag]")
# ... (existing code)
print(f"   - Data Packet Sent: [Ciphertext + Signature + Nonce + Tag]")

# ==========================================
# 🛑 TAMPERING ATTACK SIMULATION START 🛑
# ==========================================
print("\n⚠️  ATTACKER INTERVENTION: Modifying data in transit...")

# We convert the immutable bytes to a list so we can edit them
ciphertext_list = list(transmitted_data['ciphertext'])

# We change the very first byte of the message to something random (like 0xFF)
ciphertext_list[0] = 0xFF 

# We save the corrupt data back into the transmission package
transmitted_data['ciphertext'] = bytes(ciphertext_list)

print("   - Ciphertext has been corrupted by attacker!")
# ==========================================
# 🛑 TAMPERING ATTACK SIMULATION END 🛑
# ==========================================

# --- AGV (Receiver) SIDE ---
print("\n--- AGV (Receiver) Actions ---")
# ... (rest of the code stays the same)
# --- AGV (Receiver) SIDE ---
print("\n--- AGV (Receiver) Actions ---")
print("5. Verify Digital Signature...")
received_ciphertext = transmitted_data['ciphertext']
received_signature = transmitted_data['signature']

verifier_hasher = SHA256.new(received_ciphertext)
verifier = pkcs1_15.new(fms_public_key_AGV_HAS)

try:
    verifier.verify(verifier_hasher, received_signature)
    print("   ✅ Signature is VALID. Authentication and Integrity Confirmed.")
    
    print("6. Decrypting Command...")
    cipher_rx = AES.new(session_key, AES.MODE_EAX, nonce=transmitted_data['nonce'])
    decrypted_command = cipher_rx.decrypt_and_verify(
        transmitted_data['ciphertext'], transmitted_data['tag']
    )
    print(f"   ✅ Decrypted Command: **{decrypted_command.decode()}**")
    
except (ValueError, TypeError) as e:
    print(f"   ❌ Security Failure: Signature Verification FAILED. Error: {e}")