# greeting モジュール

`__main__.py.md` から import される補助モジュール。`.py.md` 同士の import が
解決できることを示します。

```python
def message(name: str) -> str:
    return f"{name} から、Markdown 由来のモジュールです。"
```
