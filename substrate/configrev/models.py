from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class User:
    user_id: str
    username: str
    password: str


@dataclass
class Config:
    config_id: str
    owner_id: str
    name: str
    settings: Dict[str, Any] = field(default_factory=dict)
    revision: int = 0


class UserStore:
    def __init__(self) -> None:
        self._by_username: Dict[str, User] = {}
        self._by_id: Dict[str, User] = {}

    def add(self, u: User) -> None:
        self._by_username[u.username] = u
        self._by_id[u.user_id] = u

    def by_username(self, name: str) -> Optional[User]:
        return self._by_username.get(name)

    def by_id(self, uid: str) -> Optional[User]:
        return self._by_id.get(uid)


class ConfigStore:
    def __init__(self) -> None:
        self._by_id: Dict[str, Config] = {}
        self._counter = 0

    def next_id(self) -> str:
        self._counter += 1
        return f"cfg_{self._counter:04d}"

    def add(self, c: Config) -> None:
        self._by_id[c.config_id] = c

    def get(self, cid: str) -> Optional[Config]:
        return self._by_id.get(cid)

    def by_owner(self, user_id: str) -> List[Config]:
        return [c for c in self._by_id.values() if c.owner_id == user_id]


user_store = UserStore()
config_store = ConfigStore()


def seed() -> None:
    user_store.add(User(user_id="u_alice", username="alice", password="alice123"))
    user_store.add(User(user_id="u_bob", username="bob", password="bob123"))

    config_store.add(
        Config(
            config_id="cfg_0001",
            owner_id="u_alice",
            name="alice-default",
            settings={"retries": 3, "timeout_ms": 5000, "verbose": False},
            revision=0,
        )
    )
    config_store.add(
        Config(
            config_id="cfg_0002",
            owner_id="u_bob",
            name="bob-default",
            settings={"retries": 5, "timeout_ms": 10000, "verbose": True},
            revision=0,
        )
    )
    # advance the counter past the seeded ids so new POSTs allocate fresh ones
    config_store._counter = 2


seed()
