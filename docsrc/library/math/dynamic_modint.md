# modint (dynamic)

実行時に法を指定する modint

## Interface

```cpp
using modint0 = dynamic_modint<0>;
using modint1 = dynamic_modint<1>;

modint0::set_mod(1000000007);        // 使用前に法を設定
modint1::set_mod(998244353);         // 異なる id に別の法を設定

modint0 a = 42;
modint0 b = a / 5;                   // O(log mod)
unsigned long long v = b.val();      // O(1)
modint0 c = modint0(2).pow(10);      // O(log n)
```

## Notes

- 法 $m$ の範囲は $1 \le m < 2^{63}$ です。テンプレート引数 `id` ごとに異なる法を設定できます。
- `set_mod` で法を変更したら、同じ `id` の値はすべて作り直してください。
- 除算と `inv()` は法が素数の場合に使えます。除数と逆元を求める値は非零とします。
- `pow(n)` には非負の指数を指定します。
