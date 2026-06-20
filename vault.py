import base64
import json
import os
import sys
from getpass import getpass

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives.kdf.argon2 import Argon2id


class Vault:
    def __init__(self, filename: str = "vault.bin") -> None:
        if os.path.exists(filename):
            with open("salt.bin", "rb") as f:
                self.salt = f.read()
            key = self.derive_key(getpass("Enter password: "))
            with open("vault.bin", "rb") as f:
                raw = f.read()
            self.fernet = Fernet(key)
            try:
                self.table = json.loads(self.fernet.decrypt(raw))
            except InvalidToken:
                print("Error: invalid token.")
                sys.exit(1)

        else:
            self.salt = os.urandom(16)
            with open("salt.bin", "wb") as f:
                f.write(self.salt)
            print("No vault found. Please create a master password to derive your key:")
            key = self.derive_key(getpass("Enter password: "))
            self.fernet = Fernet(key)
            self.table = {}

    def derive_key(self, password) -> bytes:
        kdf = Argon2id(
            salt=self.salt,
            length=32,
            iterations=1,
            lanes=4,
            memory_cost=2**21,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))

    def add_entry(self, name: str, username: str, password: str) -> None:
        if name in self.table:
            print("Entry already exists. Overrwriting entry:")
        self.table[name] = {"username": username, "password": password}

    def remove_entry(self, name: str) -> None:
        if name in self.table:
            del self.table[name]
            print(f"Successfully deleted {name} and associated data.")
        else:
            raise KeyError("Record not found.")

    def edit_password(self, name: str, password: str) -> None:
        if name in self.table:
            self.table[name]["password"] = password
        else:
            raise KeyError("Record not found.")

    def edit_username(self, name: str, username: str) -> None:
        if name in self.table:
            self.table[name]["username"] = username
        else:
            raise KeyError("Record not found.")

    def get(self, name: str) -> tuple[str, str]:
        if name in self.table:
            return self.table[name]["username"], self.table[name]["password"]
        else:
            raise KeyError("Record not found.")

    def dump(self, filepath: str = "vault.bin") -> None:
        json_string = json.dumps(self.table)
        raw = self.fernet.encrypt(json_string.encode())
        with open(filepath, "wb") as f:
            f.write(raw)
