# app パッケージのエントリポイント

`mdsrc run tutorials/app/` で、この `__main__.py` が実行されます
（`python dir/` と同じ規約）。同じディレクトリの `greeting.py.md` を import します。

```python
from greeting import message

print(message("mdsrc"))
```
