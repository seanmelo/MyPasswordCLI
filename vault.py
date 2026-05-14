import json
import os


class Vault:
    def __init__(self, filename):
        if os.path.exists(filename):
            with open(filename, "r") as f:
                self.table = json.load(f)
        else:
            self.table = {}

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

    def get(self, name):
        if name in self.table:
            return self.table[name]["username"], self.table[name]["password"]
        else:
            raise KeyError("Record not found.")

    def dump(self, filepath="vault.json"):
        with open(filepath, "w") as f:
            json.dump(self.table, f)
