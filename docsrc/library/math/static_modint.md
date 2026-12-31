# modint (static)

コンパイル時に法を指定する modint

## Interface

```cpp
constexpr int MOD = 998244353;
using modint = static_modint<MOD>;

modint a = 42;
modint b = a / 5;                    // O(log mod)
int v = b.val();                     // O(1)
modint c = modint(2).pow(10);        // O(log n)
```

## Notes

- テンプレート引数には $1$ 以上の法を指定します。
- 除算と `inv()` は法が素数の場合に使えます。除数と逆元を求める値は非零とします。
- `pow(n)` には非負の指数を指定します。
