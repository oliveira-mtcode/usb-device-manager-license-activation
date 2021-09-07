#!/usr/bin/env python3
"""
Generate RSA key pairs for digital signature verification.
"""

import os
import sys
from pathlib import Path
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend


def generate_key_pair():
    """Generate RSA key pair for digital signatures."""
    # Create keys directory
    keys_dir = Path("keys")
    keys_dir.mkdir(exist_ok=True)
    
    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend()
    )
    
    # Get public key
    public_key = private_key.public_key()
    
    # Save private key
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption()
    )
    
    with open(keys_dir / "private.pem", "wb") as f:
        f.write(private_pem)
    
    # Save public key
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo
    )
    
    with open(keys_dir / "public.pem", "wb") as f:
        f.write(public_pem)
    
    print("RSA key pair generated successfully!")
    print(f"Private key: {keys_dir / 'private.pem'}")
    print(f"Public key: {keys_dir / 'public.pem'}")
    print("\nIMPORTANT: Keep the private key secure and never share it!")


if __name__ == "__main__":
    generate_key_pair()


