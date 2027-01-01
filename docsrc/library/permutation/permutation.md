# Permutation

順列の合成・逆置換・符号の計算

## Interface

```cpp
Permutation p(n);          // 長さ n の恒等置換
Permutation q(v);          // vector<int> から構築
Permutation r = p * q;     // q を適用してから p を適用
p *= q;                    // p = p * q
Permutation s = p.inv();   // 逆置換
int sign = p.sign();       // 偶置換なら 1、奇置換なら -1
```

## Notes

- `std::vector<int>` を継承し、`p[i]` は $i$ の移動先を表します。要素を直接書き換えた場合も、置換の操作を呼ぶときは $0$ 以上 $n$ 未満の整数を 1 回ずつ含むようにしてください。
- `p.inv()` は逆置換を返します。`s = p.inv()` とすると、`p[i] = j` のとき `s[j] = i` です。例えば `p = {2, 0, 1}` なら `s = {1, 2, 0}` です。
- 同じ長さの置換を合成できます。`(p * q)[i] = p[q[i]]` です。
- 上記の操作の時間計算量はいずれも $O(n)$ です。
