# Backward-compatibility shim — constants are now defined in log_formatter.py.
# All existing `from golemator.utils.config import LOGGER_LEVEL` imports continue to work.
from golemator.utils.log_formatter import LOGGER_FORMAT, LOGGER_LEVEL  # noqa: F401
