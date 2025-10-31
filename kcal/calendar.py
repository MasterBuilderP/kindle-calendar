import importlib
import pkgutil
from datetime import datetime, time, timezone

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


def localize_all_day_events(events):
    local_tz = datetime.now().tzinfo
    ret = {}
    for key, event in events.items():
        utc_start = event["start_dt"].astimezone(timezone.utc)
        utc_end = event["end_dt"].astimezone(timezone.utc)
        if utc_start.time() == time(0, 0) and utc_end.time() == time(0, 0):
            ret[key] = {
                **event,
                "start_dt": event["start_dt"].replace(tzinfo=local_tz),
                "end_dt": event["end_dt"].replace(tzinfo=local_tz),
            }
        else:
            ret[key] = event
    return ret


def main():
    existing = cache().keys()
    data = {}
    for source in sources:
        data.update(localize_all_day_events(source()))
    all = cache(data).keys()

    new = all - existing
    if len(new) > 0:
        print(f"Found {len(new)} new events")

    cleaned = existing - all
    if len(cleaned) > 0:
        print(f"Cleaned up {len(cleaned)} events")
