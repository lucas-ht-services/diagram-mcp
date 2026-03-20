import hmac

from fastmcp.server.auth import AccessToken, TokenVerifier


class BearerTokenVerifier(TokenVerifier):
    def __init__(self, token: str) -> None:
        super().__init__()
        self.__token = token

    async def verify_token(self, token: str) -> AccessToken | None:
        if not hmac.compare_digest(token, self.__token):
            return None

        return AccessToken(token=token, client_id="bearer", scopes=[])


def get_auth_provider(token: str | None) -> BearerTokenVerifier | None:
    if not token:
        return None

    return BearerTokenVerifier(token)
