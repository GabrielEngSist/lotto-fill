"""Interface web local do Lotto Fill."""


def __getattr__(name):
    if name == "main":
        from caixa_apostas.presentation.api.app import main
        return main
    if name == "app":
        from caixa_apostas.presentation.api.app import app
        return app
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
