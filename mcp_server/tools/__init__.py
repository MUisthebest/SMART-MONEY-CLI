"""
Tool registry. Importing this package imports every submodule, which triggers
the @mcp.tool() decorators and registers each function on the FastMCP server.

Order-independent: no submodule relies on another's tools being registered
first — they all only depend on `..core`.
"""

from . import auth               # noqa: F401
from . import users              # noqa: F401
from . import income             # noqa: F401
from . import financial_profile  # noqa: F401
from . import budgets            # noqa: F401
from . import transactions       # noqa: F401
from . import projects           # noqa: F401
from . import ai_extraction      # noqa: F401
from . import investment         # noqa: F401
from . import agent              # noqa: F401
