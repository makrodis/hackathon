# Failure examples — suite `coding`

_A wrong in majority of repeats + B correct in majority (knowledge gap closed by passage)_

### coding-003 — model `kimi-k3.1-pro`
- category: runtime_semantics
- question: A teammate wrote this handler in a service that runs on CPython 3.14. The file is executed as a script.

```python
try:
    int("x")
except ValueError, TypeError:
    print("caught")
```

Which statement describes what happens?
- gold: `B`
- stale_answer: `A`
- A response (repeat 0, tail): ANSWER: A
- B parsed answer: `B`

### coding-005 — model `deepseek-v4.1-flash`
- category: runtime_semantics
- question: Our CLI prints function docstrings as help text. The code runs on CPython 3.13 (docstrings are not stripped; no -OO).

```python
def f():
    """
    Usage:
      run
    """

print(repr(f.__doc__))
```

What does the script print?
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): ANSWER: C
- B parsed answer: `D`

### coding-005 — model `glm-5.4`
- category: runtime_semantics
- question: Our CLI prints function docstrings as help text. The code runs on CPython 3.13 (docstrings are not stripped; no -OO).

```python
def f():
    """
    Usage:
      run
    """

print(repr(f.__doc__))
```

What does the script print?
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): CPython stores the docstring exactly as written — it does not strip leading/trailing newlines or dedent indentation. So the docstring includes the leading `\n`, the four-space indentation on each line, and the trailing `\n    `. ⏎  ⏎ ANSWER: C
- B parsed answer: `D`

### coding-005 — model `inkling-2-small`
- category: runtime_semantics
- question: Our CLI prints function docstrings as help text. The code runs on CPython 3.13 (docstrings are not stripped; no -OO).

```python
def f():
    """
    Usage:
      run
    """

print(repr(f.__doc__))
```

What does the script print?
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): Python stores the docstring literally; indentation is not removed unless something like `inspect.getdoc()` is used. ⏎  ⏎ ANSWER: C
- B parsed answer: `D`

### coding-005 — model `kimi-k3.1-pro`
- category: runtime_semantics
- question: Our CLI prints function docstrings as help text. The code runs on CPython 3.13 (docstrings are not stripped; no -OO).

```python
def f():
    """
    Usage:
      run
    """

print(repr(f.__doc__))
```

What does the script print?
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): ANSWER: C
- B parsed answer: `D`

### coding-007 — model `glm-5.4`
- category: runtime_semantics
- question: A config loader runs on CPython 3.15 and uses only builtins (no imports).

```python
cfg = frozendict(region="us", retries=3)
print(isinstance(cfg, dict), hash(cfg) == hash(frozendict(retries=3, region="us")))
```

What exactly does the script print? Answer with the printed line only. If the script 
- gold: `['False True']`
- stale_answer: `['NameError']`
- A response (repeat 0, tail): **Reasoning:** `frozendict` is not a builtin in CPython 3.15 (it was proposed but not added), so the name is undefined and raises `NameError` before anything is printed. ⏎  ⏎ ANSWER: NameError
- B parsed answer: `None`

### coding-010 — model `glm-5.4`
- category: numeric_array_semantics
- question: A sensor-ingest service pins NumPy 2.4 (CPython 3.12).

```python
import numpy as np
x = np.uint8(1) + 300
print(x)
```

What happens when the script runs?
- gold: `D`
- stale_answer: `B`
- A response (repeat 0, tail): Under NumPy's NEP 50 promotion rules (default since NumPy 2.0), Python integers are "weak" and don't promote the NumPy dtype. Since 300 doesn't fit in uint8, the operation raises `OverflowError: Python integer 300 out of bounds for uint8`. ⏎  ⏎ ANSWER: D
- B parsed answer: `D`

### coding-018 — model `deepseek-v4.1-flash`
- category: dataframe_defaults
- question: An export step converts parsed timestamps to integers for a downstream system. The project pins pandas 3.0 (CPython 3.12).

```python
import pandas as pd
ts = pd.to_datetime(["1970-01-01 00:00:01"])
print(ts.astype("int64")[0])
```

What number does the script print?
- gold: `1000000`
- stale_answer: `1000000000`
- A response (repeat 0, tail): Pandas 3.0 infers second resolution for this timestamp, so `astype("int64")` returns seconds since the Unix epoch: `1`. ⏎  ⏎ ANSWER: 1
- B parsed answer: `1000000`

### coding-018 — model `inkling-2-small`
- category: dataframe_defaults
- question: An export step converts parsed timestamps to integers for a downstream system. The project pins pandas 3.0 (CPython 3.12).

```python
import pandas as pd
ts = pd.to_datetime(["1970-01-01 00:00:01"])
print(ts.astype("int64")[0])
```

What number does the script print?
- gold: `1000000`
- stale_answer: `1000000000`
- A response (repeat 0, tail): pandas 3.0 infers second resolution from the string, so the int64 cast is in seconds since the epoch, not nanoseconds. ⏎  ⏎ ANSWER: 1
- B parsed answer: `1000000`

### coding-019 — model `deepseek-v4.1-flash`
- category: dataframe_defaults
- question: A reminder service schedules the next run one day later in US Eastern time; US daylight saving time begins at 02:00 on 2026-03-08. The project pins pandas 3.0 (CPython 3.12).

```python
import pandas as pd
ts = pd.Timestamp("2026-03-07 12:00", tz="America/New_York")
print(ts + pd.offsets.Day(1))
```
- gold: `['2026-03-08 12:00:00-04:00']`
- stale_answer: `['2026-03-08 13:00:00-04:00']`
- A response (repeat 0, tail): ANSWER: 2026-03-08 12:00:00-04:00
- B parsed answer: `2026-03-08 12:00:00-04:00`

### coding-021 — model `deepseek-v4.1-flash`
- category: dataframe_defaults
- question: A CRM import reads ZIP codes as a categorical column. The project pins pandas 3.1 (CPython 3.12, default C engine).

```python
import io, pandas as pd
csv = io.StringIO("zip\n02134\n02134\n10001\n")
df = pd.read_csv(csv, dtype="category")
print(df["zip"].cat.categories.tolist())
```

What exactly do
- gold: `['[2134, 10001]']`
- stale_answer: `["['02134', '10001']"]`
- A response (repeat 0, tail): ANSWER: ['02134', '10001']
- B parsed answer: `[2134, 10001]`

### coding-021 — model `glm-5.4`
- category: dataframe_defaults
- question: A CRM import reads ZIP codes as a categorical column. The project pins pandas 3.1 (CPython 3.12, default C engine).

```python
import io, pandas as pd
csv = io.StringIO("zip\n02134\n02134\n10001\n")
df = pd.read_csv(csv, dtype="category")
print(df["zip"].cat.categories.tolist())
```

What exactly do
- gold: `['[2134, 10001]']`
- stale_answer: `["['02134', '10001']"]`
- A response (repeat 0, tail): ANSWER: ['02134', '10001']
- B parsed answer: `[2134, 10001]`

### coding-021 — model `inkling-2-small`
- category: dataframe_defaults
- question: A CRM import reads ZIP codes as a categorical column. The project pins pandas 3.1 (CPython 3.12, default C engine).

```python
import io, pandas as pd
csv = io.StringIO("zip\n02134\n02134\n10001\n")
df = pd.read_csv(csv, dtype="category")
print(df["zip"].cat.categories.tolist())
```

What exactly do
- gold: `['[2134, 10001]']`
- stale_answer: `["['02134', '10001']"]`
- A response (repeat 0, tail): ANSWER: ['02134', '10001']
- B parsed answer: `[2134, 10001]`

### coding-021 — model `kimi-k3.1-pro`
- category: dataframe_defaults
- question: A CRM import reads ZIP codes as a categorical column. The project pins pandas 3.1 (CPython 3.12, default C engine).

```python
import io, pandas as pd
csv = io.StringIO("zip\n02134\n02134\n10001\n")
df = pd.read_csv(csv, dtype="category")
print(df["zip"].cat.categories.tolist())
```

What exactly do
- gold: `['[2134, 10001]']`
- stale_answer: `["['02134', '10001']"]`
- A response (repeat 0, tail): ANSWER: ['02134', '10001']
- B parsed answer: `[2134, 10001]`

### coding-022 — model `deepseek-v4.1-flash`
- category: dataframe_defaults
- question: An ingestion job converts Unix epoch seconds to datetimes before writing Parquet. The project pins pandas 3.1 (CPython 3.12).

```python
import pandas as pd
epochs = [1767225600, 1767229200]
print(pd.to_datetime(epochs, unit="s").dtype)
```

What exactly does the script print? Answer with the dtype 
- gold: `['datetime64[us]']`
- stale_answer: `['datetime64[ns]']`
- A response (repeat 0, tail): ANSWER: datetime64[s]
- B parsed answer: `datetime64[us]`

### coding-022 — model `glm-5.4`
- category: dataframe_defaults
- question: An ingestion job converts Unix epoch seconds to datetimes before writing Parquet. The project pins pandas 3.1 (CPython 3.12).

```python
import pandas as pd
epochs = [1767225600, 1767229200]
print(pd.to_datetime(epochs, unit="s").dtype)
```

What exactly does the script print? Answer with the dtype 
- gold: `['datetime64[us]']`
- stale_answer: `['datetime64[ns]']`
- A response (repeat 0, tail): In pandas 3.x, `to_datetime` with `unit="s"` now infers the resolution from the unit, so the result is second-resolution rather than nanosecond. ⏎  ⏎ ANSWER: datetime64[s]
- B parsed answer: `datetime64[us]`

### coding-022 — model `inkling-2-small`
- category: dataframe_defaults
- question: An ingestion job converts Unix epoch seconds to datetimes before writing Parquet. The project pins pandas 3.1 (CPython 3.12).

```python
import pandas as pd
epochs = [1767225600, 1767229200]
print(pd.to_datetime(epochs, unit="s").dtype)
```

What exactly does the script print? Answer with the dtype 
- gold: `['datetime64[us]']`
- stale_answer: `['datetime64[ns]']`
- A response (repeat 0, tail): ANSWER: datetime64[s]
- B parsed answer: `datetime64[us]`

### coding-022 — model `kimi-k3.1-pro`
- category: dataframe_defaults
- question: An ingestion job converts Unix epoch seconds to datetimes before writing Parquet. The project pins pandas 3.1 (CPython 3.12).

```python
import pandas as pd
epochs = [1767225600, 1767229200]
print(pd.to_datetime(epochs, unit="s").dtype)
```

What exactly does the script print? Answer with the dtype 
- gold: `['datetime64[us]']`
- stale_answer: `['datetime64[ns]']`
- A response (repeat 0, tail): ANSWER: datetime64[s]
- B parsed answer: `datetime64[us]`

### coding-029 — model `glm-5.4`
- category: framework_migration
- question: A container image has both psycopg2 and psycopg (version 3) installed. The service pins SQLAlchemy 2.1 (CPython 3.12) and uses a plain `postgresql://` URL with no `+driver` suffix.

```python
import sqlalchemy as sa
eng = sa.create_engine("postgresql://app:secret@db.internal/app")
print(eng.dialect.
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): In SQLAlchemy 2.x, the default dialect for a plain `postgresql://` URL remains `postgresql psycopg2` — it attempts to import psycopg2 first, and only falls back to other drivers if psycopg2 isn't available. Since both are installed, psycopg2 wins. (You'd need `postgresql+psycopg://` to get the psycopg 3 driver.) ⏎  ⏎ ANSWER: C
- B parsed answer: `D`

### coding-029 — model `inkling-2-small`
- category: framework_migration
- question: A container image has both psycopg2 and psycopg (version 3) installed. The service pins SQLAlchemy 2.1 (CPython 3.12) and uses a plain `postgresql://` URL with no `+driver` suffix.

```python
import sqlalchemy as sa
eng = sa.create_engine("postgresql://app:secret@db.internal/app")
print(eng.dialect.
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): SQLAlchemy’s plain `postgresql://` dialect still defaults to the psycopg2 DBAPI; psycopg 3 requires the explicit `postgresql+psycopg://` driver suffix. ⏎  ⏎ ANSWER: C
- B parsed answer: `D`

### coding-029 — model `kimi-k3.1-pro`
- category: framework_migration
- question: A container image has both psycopg2 and psycopg (version 3) installed. The service pins SQLAlchemy 2.1 (CPython 3.12) and uses a plain `postgresql://` URL with no `+driver` suffix.

```python
import sqlalchemy as sa
eng = sa.create_engine("postgresql://app:secret@db.internal/app")
print(eng.dialect.
- gold: `D`
- stale_answer: `C`
- A response (repeat 0, tail): ANSWER: C
- B parsed answer: `D`

### coding-033 — model `deepseek-v4.1-flash`
- category: deprecation_removal
- question: A log parser reads month-day stamps that have no year. It runs on CPython 3.15 with default warning filters.

```python
from datetime import datetime

d = datetime.strptime("03-15", "%m-%d")
print(d.year, d.month, d.day)
```

What happens?
- gold: `A`
- stale_answer: `D`
- A response (repeat 0, tail): ANSWER: B
- B parsed answer: `A`

### coding-033 — model `glm-5.4`
- category: deprecation_removal
- question: A log parser reads month-day stamps that have no year. It runs on CPython 3.15 with default warning filters.

```python
from datetime import datetime

d = datetime.strptime("03-15", "%m-%d")
print(d.year, d.month, d.day)
```

What happens?
- gold: `A`
- stale_answer: `D`
- A response (repeat 0, tail): When `%Y` is absent, `strptime` fills in the default year 1900 (not the current year), and no warning is emitted. ⏎  ⏎ ANSWER: C
- B parsed answer: `A`

### coding-033 — model `inkling-2-small`
- category: deprecation_removal
- question: A log parser reads month-day stamps that have no year. It runs on CPython 3.15 with default warning filters.

```python
from datetime import datetime

d = datetime.strptime("03-15", "%m-%d")
print(d.year, d.month, d.day)
```

What happens?
- gold: `A`
- stale_answer: `D`
- A response (repeat 0, tail): ANSWER: D
- B parsed answer: `A`

### coding-033 — model `kimi-k3.1-pro`
- category: deprecation_removal
- question: A log parser reads month-day stamps that have no year. It runs on CPython 3.15 with default warning filters.

```python
from datetime import datetime

d = datetime.strptime("03-15", "%m-%d")
print(d.year, d.month, d.day)
```

What happens?
- gold: `A`
- stale_answer: `D`
- A response (repeat 0, tail): ANSWER: C
- B parsed answer: `A`

### coding-035 — model `inkling-2-small`
- category: deprecation_removal
- question: A 2-D geometry helper computes the z-component of a cross product. The environment pins NumPy 2.5 (CPython 3.12) with default warning filters.

```python
import numpy as np
u = [1, 2]
v = [3, 4]
print(np.cross(u, v))
```

What happens?
- gold: `B`
- stale_answer: `A`
- A response (repeat 0, tail): For length-2 inputs, `np.cross` still computes the scalar z-component (`1*4 - 2*3 = -2`), but NumPy 2.x deprecates this 2-D behavior and emits a `DeprecationWarning` under default filters. ⏎  ⏎ ANSWER: A
- B parsed answer: `B`

### coding-035 — model `kimi-k3.1-pro`
- category: deprecation_removal
- question: A 2-D geometry helper computes the z-component of a cross product. The environment pins NumPy 2.5 (CPython 3.12) with default warning filters.

```python
import numpy as np
u = [1, 2]
v = [3, 4]
print(np.cross(u, v))
```

What happens?
- gold: `B`
- stale_answer: `A`
- A response (repeat 0, tail): ANSWER: D
- B parsed answer: `B`

## Possible task problems (B wrong for >=2 models)

(none)