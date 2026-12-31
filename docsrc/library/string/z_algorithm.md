# Z Algorithm

列 $S$ と各接尾辞の最長共通接頭辞の長さを $O(|S|)$ 時間で求めます

列 $S$ の長さを $n$ とすると、各 $i$ に対して次の値を求めます。

$$
z[i] = \max \{ k \mid S[0..k) = S[i..i+k) \}, \quad z[0] = n
$$

## Interface

```cpp
vector<int> z = z_algorithm(s);   // std::string, O(n)
vector<int> z = z_algorithm(v);   // std::vector<T>, O(n)
```

## Notes

- 空でない文字列または列を指定します。各要素は `==` で比較できる必要があります。
- `z[i]` は、列全体と位置 `i` から始まる接尾辞を先頭から比較したときに、連続して一致する要素の個数です。`z[0]` は列の長さです。
