from calendar import c

from django.core.cache import cache


class CacheMixin:
    def set_get_cache(self, query, cache_name, cache_timeout):
        
        data = cache.get(cache_name)
        
        if not data:
            data = query
            cache.set(cache_name, data, cache_timeout)
        
        return data