import importlib
import pkgutil

from . import cal_sources
from .cache import cache

sources = []
for module_info in pkgutil.iter_modules(
    cal_sources.__path__, cal_sources.__name__ + "."
):
    try:
        module = importlib.import_module(module_info.name)
        sources.append(module.get_events)
    except (ImportError, AttributeError) as e:
        print(f"Source {module_info.name.split('.')[-1]} could not be loaded: {e}")


def main():
    existing = cache().keys()
    data = {}
    for source in sources:
        data.update(source())
    all = cache(data).keys()

    new = all - existing
    if len(new) > 0:
        print(f"Found {len(new)} new events")

    cleaned = existing - all
    if len(cleaned) > 0:
        print(f"Cleaned up {len(cleaned)} events")
