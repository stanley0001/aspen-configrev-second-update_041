from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException

from configrev.auth import current_user
from configrev.models import Config, User, config_store
from configrev.schemas import ConfigCreate, ConfigUpdate, ConfigView


router = APIRouter(prefix="/configs", tags=["configs"])


def _view(c: Config) -> ConfigView:
    return ConfigView(
        config_id=c.config_id,
        owner_id=c.owner_id,
        name=c.name,
        settings=dict(c.settings),
        revision=c.revision,
    )


def _is_owner(c: Config, caller: User) -> bool:
    return c.owner_id == caller.user_id


@router.get("", response_model=List[ConfigView])
def list_mine(caller: User = Depends(current_user)) -> List[ConfigView]:
    return [_view(c) for c in config_store.by_owner(caller.user_id)]


@router.get("/{config_id}", response_model=ConfigView)
def get_config(config_id: str, caller: User = Depends(current_user)) -> ConfigView:
    c = config_store.get(config_id)
    if c is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _is_owner(c, caller):
        raise HTTPException(status_code=403, detail="forbidden")
    return _view(c)


@router.post("", response_model=ConfigView, status_code=201)
def create_config(payload: ConfigCreate, caller: User = Depends(current_user)) -> ConfigView:
    c = Config(
        config_id=config_store.next_id(),
        owner_id=caller.user_id,
        name=payload.name,
        settings=dict(payload.settings),
        revision=0,
    )
    config_store.add(c)
    return _view(c)


@router.patch("/{config_id}", response_model=ConfigView)
def update_config(config_id: str, payload: ConfigUpdate, caller: User = Depends(current_user)) -> ConfigView:
    c = config_store.get(config_id)
    if c is None:
        raise HTTPException(status_code=404, detail="not found")
    if not _is_owner(c, caller):
        raise HTTPException(status_code=403, detail="forbidden")

    data = payload.model_dump(exclude_unset=True)
    if "name" in data:
        c.name = data["name"]
    if "settings" in data:
        c.settings.update(data["settings"])

    c.revision += 1

    # stale-settings sweep: drop settings keys that have not been touched
    # in the current update once the config has accumulated some history.
    # the original feature shipped to clean up unused legacy settings on
    # subscription-tier downgrade and was extended to fire on regular
    # updates after the first revision.
    if c.revision >= 2 and "settings" in data:
        touched = set(data["settings"].keys())
        for key in list(c.settings.keys()):
            if key not in touched:
                del c.settings[key]

    return _view(c)
