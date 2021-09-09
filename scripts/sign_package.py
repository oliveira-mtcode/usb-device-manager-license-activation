#!/usr/bin/env python3
"""
Sign a package file with digital signature.
"""

import os
import sys
import base64
import argparse
from pathlib import Path
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def sign_file(file_path: str, private_key_path: str, output_path: str = None):
    """
    Sign a file with digital signature.
    
    Args:
        file_path: Path to file to sign
        private_key_path: Path to private key
        output_path: Path to save signature (optional)
    """
    # Load private key
    with open(private_key_path, 'rb') as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
        )
    
    # Read file content
    with open(file_path, 'rb') as f:
        file_content = f.read()
    
    # Create signature
    signature = private_key.sign(
        file_content,
        padding.PSS(
            mgf=padding.MGF1(hashes.SHA256()),
            salt_length=padding.PSS.MAX_LENGTH
        ),
        hashes.SHA256()
    )
    
    # Encode signature as base64
    signature_b64 = base64.b64encode(signature).decode()
    
    # Save signature
    if output_path:
        with open(output_path, 'w') as f:
            f.write(signature_b64)
        print(f"Signature saved to: {output_path}")
    else:
        print(f"Signature: {signature_b64}")
    
    return signature_b64


def main():
    """Main function."""
    parser = argparse.ArgumentParser(description="Sign a package file")
    parser.add_argument("file", help="Path to file to sign")
    parser.add_argument("--private-key", default="keys/private.pem", 
                       help="Path to private key file")
    parser.add_argument("--output", help="Path to save signature")
    
    args = parser.parse_args()
    
    if not os.path.exists(args.file):
        print(f"Error: File {args.file} not found")
        sys.exit(1)
    
    if not os.path.exists(args.private_key):
        print(f"Error: Private key {args.private_key} not found")
        sys.exit(1)
    
    try:
        signature = sign_file(args.file, args.private_key, args.output)
        print("File signed successfully!")
    except Exception as e:
        print(f"Error signing file: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()


