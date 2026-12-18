from dynaconf import DataDict
from fastapi import HTTPException, Request, status

from mrok.authentication.manager import HTTPAuthManager
from mrok.conf import Settings
from mrok.controller.errors import AuthenticationConfigError


def get_auth_settings(settings: Settings) -> DataDict:
    return settings.controller.get("auth") or DataDict({})


def validate_auth_settings(auth_settings: DataDict) -> None:
    if not auth_settings.get("backends"):
        raise AuthenticationConfigError("No authentication backends are configured.")


def build_fastapi_auth_dependencies(auth_manager: HTTPAuthManager):
    async def auth_dependency(request: Request):
        identity = await auth_manager(request.scope)
        if identity is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized",
            )
        return identity

    return auth_dependency
