import threading


class ThreadScopedModel:
    def __init__(self, factory):
        object.__setattr__(self, '_factory', factory)
        object.__setattr__(self, '_scope', threading.local())

    def _instance(self):
        scope = object.__getattribute__(self, '_scope')
        instance = getattr(scope, 'instance', None)
        if instance is None:
            instance = object.__getattribute__(self, '_factory')()
            scope.instance = instance
        return instance

    def __getattr__(self, name):
        return getattr(self._instance(), name)

    def __setattr__(self, name, value):
        setattr(self._instance(), name, value)

    def __delattr__(self, name):
        delattr(self._instance(), name)

    def __repr__(self):
        factory = object.__getattribute__(self, '_factory')
        return f"<ThreadScopedModel {getattr(factory, '__name__', factory)!r}>"


def scoped(factory):
    return ThreadScopedModel(factory)
