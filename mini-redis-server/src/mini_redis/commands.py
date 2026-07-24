"""Command dispatch table.

Each handler receives the shared :class:`~mini_redis.store.Store` and the list of
already-decoded argument strings (the command name excluded) and returns a value
that :func:`mini_redis.protocol.encode` knows how to serialize.
"""

from .protocol import Error, SimpleString

OK = SimpleString("OK")
PONG = SimpleString("PONG")


def _as_str(value):
    return value.decode() if isinstance(value, (bytes, bytearray)) else str(value)


def _wrongtype():
    return Error("WRONGTYPE Operation against a key holding the wrong kind of value")


class CommandError(Exception):
    """Signals a RESP error reply with a specific message."""


def _need(args, n, name):
    if len(args) < n:
        raise CommandError("ERR wrong number of arguments for '%s' command" % name.lower())


def cmd_ping(store, args):
    if args:
        return args[0]
    return PONG


def cmd_echo(store, args):
    _need(args, 1, "ECHO")
    return args[0]


def cmd_set(store, args):
    _need(args, 2, "SET")
    key = _as_str(args[0])
    value = args[1]
    expire_seconds = None
    nx = xx = False
    i = 2
    while i < len(args):
        opt = _as_str(args[i]).upper()
        if opt == "EX":
            i += 1
            expire_seconds = int(_as_str(args[i]))
        elif opt == "PX":
            i += 1
            expire_seconds = int(_as_str(args[i])) / 1000.0
        elif opt == "NX":
            nx = True
        elif opt == "XX":
            xx = True
        else:
            raise CommandError("ERR syntax error")
        i += 1
    exists = store.exists(key)
    if nx and exists:
        return None
    if xx and not exists:
        return None
    store.set(key, value, expire_seconds=expire_seconds)
    return OK


def cmd_get(store, args):
    _need(args, 1, "GET")
    try:
        return store.get(_as_str(args[0]))
    except TypeError:
        return _wrongtype()


def cmd_del(store, args):
    _need(args, 1, "DEL")
    return sum(1 for key in args if store.delete(_as_str(key)))


def cmd_exists(store, args):
    _need(args, 1, "EXISTS")
    return sum(1 for key in args if store.exists(_as_str(key)))


def cmd_expire(store, args):
    _need(args, 2, "EXPIRE")
    ok = store.set_expiry(_as_str(args[0]), int(_as_str(args[1])))
    return 1 if ok else 0


def cmd_ttl(store, args):
    _need(args, 1, "TTL")
    return store.ttl(_as_str(args[0]))


def cmd_incr(store, args):
    _need(args, 1, "INCR")
    return _incrby(store, _as_str(args[0]), 1)


def cmd_decr(store, args):
    _need(args, 1, "DECR")
    return _incrby(store, _as_str(args[0]), -1)


def cmd_incrby(store, args):
    _need(args, 2, "INCRBY")
    return _incrby(store, _as_str(args[0]), int(_as_str(args[1])))


def _incrby(store, key, amount):
    try:
        return store.incrby(key, amount)
    except TypeError:
        return _wrongtype()
    except ValueError as exc:
        return Error("ERR " + str(exc))


def cmd_append(store, args):
    _need(args, 2, "APPEND")
    try:
        return store.append(_as_str(args[0]), args[1])
    except TypeError:
        return _wrongtype()


def cmd_keys(store, args):
    pattern = _as_str(args[0]) if args else "*"
    return [k.encode() for k in store.keys(pattern)]


def cmd_type(store, args):
    _need(args, 1, "TYPE")
    return SimpleString(store.type_of(_as_str(args[0])))


def cmd_flushall(store, args):
    store.flushall()
    return OK


def cmd_lpush(store, args):
    _need(args, 2, "LPUSH")
    try:
        return store.lpush(_as_str(args[0]), args[1:])
    except TypeError:
        return _wrongtype()


def cmd_rpush(store, args):
    _need(args, 2, "RPUSH")
    try:
        return store.rpush(_as_str(args[0]), args[1:])
    except TypeError:
        return _wrongtype()


def cmd_lrange(store, args):
    _need(args, 3, "LRANGE")
    try:
        return store.lrange(_as_str(args[0]), int(_as_str(args[1])), int(_as_str(args[2])))
    except TypeError:
        return _wrongtype()


def cmd_llen(store, args):
    _need(args, 1, "LLEN")
    try:
        return store.llen(_as_str(args[0]))
    except TypeError:
        return _wrongtype()


def cmd_lpop(store, args):
    _need(args, 1, "LPOP")
    try:
        return store.lpop(_as_str(args[0]))
    except TypeError:
        return _wrongtype()


def cmd_rpop(store, args):
    _need(args, 1, "RPOP")
    try:
        return store.rpop(_as_str(args[0]))
    except TypeError:
        return _wrongtype()


def cmd_command(store, args):
    # Minimal COMMAND stub so generic tooling that probes on connect succeeds.
    return []


DISPATCH = {
    "PING": cmd_ping,
    "ECHO": cmd_echo,
    "SET": cmd_set,
    "GET": cmd_get,
    "DEL": cmd_del,
    "EXISTS": cmd_exists,
    "EXPIRE": cmd_expire,
    "TTL": cmd_ttl,
    "INCR": cmd_incr,
    "DECR": cmd_decr,
    "INCRBY": cmd_incrby,
    "APPEND": cmd_append,
    "KEYS": cmd_keys,
    "TYPE": cmd_type,
    "FLUSHALL": cmd_flushall,
    "LPUSH": cmd_lpush,
    "RPUSH": cmd_rpush,
    "LRANGE": cmd_lrange,
    "LLEN": cmd_llen,
    "LPOP": cmd_lpop,
    "RPOP": cmd_rpop,
    "COMMAND": cmd_command,
}


def execute(store, parts):
    """Run a decoded command array and return a value to encode."""
    if not parts:
        return Error("ERR empty command")
    name = _as_str(parts[0]).upper()
    handler = DISPATCH.get(name)
    if handler is None:
        return Error("ERR unknown command '%s'" % _as_str(parts[0]))
    try:
        return handler(store, parts[1:])
    except CommandError as exc:
        return Error(str(exc))
    except ValueError:
        return Error("ERR value is not an integer or out of range")
