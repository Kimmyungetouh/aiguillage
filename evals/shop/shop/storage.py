"""Records kept in JSON files, one file per collection."""

import json
import os
import pathlib
import tempfile

from .errors import NotFoundError


class Collection:
    """Records of one kind, as dictionaries that hold their own `id`."""

    def __init__(self, directory, name, kind, prefix):
        self.path = pathlib.Path(directory) / (name + ".json")
        self.kind = kind
        self.prefix = prefix

    def _read(self):
        if not self.path.exists():
            return {"next": 1, "records": {}}
        with open(str(self.path), encoding="utf-8") as handle:
            return json.load(handle)

    def _write(self, content):
        # Written aside then renamed: an interrupted run leaves the old file whole.
        self.path.parent.mkdir(parents=True, exist_ok=True)
        handle, temporary = tempfile.mkstemp(dir=str(self.path.parent), suffix=".tmp")
        with os.fdopen(handle, "w", encoding="utf-8") as out:
            json.dump(content, out, indent=2, sort_keys=True)
        os.replace(temporary, str(self.path))

    def add(self, record):
        """Stores a new record under the next identifier and returns it."""
        content = self._read()
        key = "{}-{:04d}".format(self.prefix, content["next"])
        stored = dict(record, id=key)
        content["records"][key] = stored
        content["next"] += 1
        self._write(content)
        return stored

    def save(self, record):
        """Stores a record that already has its identifier."""
        content = self._read()
        content["records"][record["id"]] = dict(record)
        self._write(content)

    def find(self, key):
        return self._read()["records"].get(key)

    def get(self, key):
        record = self.find(key)
        if record is None:
            raise NotFoundError(self.kind, key)
        return record

    def all(self):
        records = self._read()["records"]
        return [records[key] for key in sorted(records)]


class Store:
    def __init__(self, directory):
        self.directory = pathlib.Path(directory)

    def collection(self, name, kind, prefix):
        return Collection(self.directory, name, kind, prefix)
