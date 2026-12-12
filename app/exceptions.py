from functools import wraps

from fastapi.responses import JSONResponse


def _invalid():
    return JSONResponse(status_code=400, content={"detail": "invalid"})


def _missing():
    return JSONResponse(status_code=404, content={"detail": "missing"})


def _broken():
    return JSONResponse(status_code=500, content={"detail": "something broke"})


def swallow(fn):
    @wraps(fn)
    def inner(*args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except (KeyError, IndexError):
            return _broken()
        except LookupError:
            return _missing()
        except ValueError:
            return _invalid()
        except Exception:
            return _broken()

    return inner
