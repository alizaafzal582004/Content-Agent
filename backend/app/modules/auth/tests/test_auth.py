import app.app as app_module
from app.modules.auth.routes.routes import router


def test_auth_router_prefix_and_tags() -> None:
    assert router.prefix == "/auth"
    assert router.tags == ["auth"]


def test_app_imports_auth_router() -> None:
    assert app_module.auth_router is router


def test_auth_endpoints_registered() -> None:
    routes = {(r.path, tuple(sorted(r.methods))) for r in router.routes}
    assert routes == {
        ("/auth/register", ("POST",)),
        ("/auth/login", ("POST",)),
        ("/auth/me", ("GET",)),
    }


def test_openapi_exposes_bearer_security() -> None:
    schemes = app_module.app.openapi()["components"]["securitySchemes"]
    assert schemes["HTTPBearer"]["scheme"] == "bearer"
