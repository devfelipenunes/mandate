class MandateError(Exception):
    pass


class ConfigError(MandateError):
    pass


class RpcError(MandateError):
    pass
