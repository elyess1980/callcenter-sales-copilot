_TOOLS = {}


def register(name, fn):
    _TOOLS[name] = fn


def get_tool(name):
    if name not in _TOOLS:
        raise KeyError(name)
    return _TOOLS[name]


def list_tools():
    return list(_TOOLS.keys())