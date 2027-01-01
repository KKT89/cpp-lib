# scripts/

## 手動で実行するもの

- `docs.py`
  ドキュメントのサイトを Zensical で作ります。`serve` はプレビューを起動してソースの変更に追従し、`build` は `site/` に出力します。Zensical に渡す前に、nav・bundle・index・Verify ページを生成し、`docsrc/` の写し（`.docs/`）にライブラリページ末尾の管理セクションと、サブライブラリのページのサイドバー用アイコンを足します。
- `conventions.py`
  規約のうち、標準のツールが検査しないもの（ファイルの配置、md の書式など）を検査します。リポジトリ直下の `make check` が、clang-format・コンパイラ・docs の build による検査と合わせて実行します。`g++`（`CXX` で変更可）と `clang-format` が必要です。
- `verify.py`
  Verify コードを登録し、AC 後に検証状況を更新します。
- `combine.py`
  提出用の `submit.cpp` を生成し、必要ならクリップボードへコピーします。

## `verify.py`

新規登録：

```shell
uv run scripts/verify.py add main.cpp \
  --url https://judge.yosupo.jp/problem/lca \
  --title "Lowest Common Ancestor"
```

検証済みとしてマーク：

```shell
uv run scripts/verify.py mark verify/library_checker/lowest_common_ancestor.cpp
uv run scripts/verify.py mark --all
uv run scripts/verify.py mark --stale
```

`--all` は未登録のファイルも登録します。`--stale` は、登録済みで hash が変わったものだけを更新します。

再提出が必要な Verify を Markdown のチェックリストで出力（Actions が作る PR の本文に使います）：

```shell
uv run scripts/verify.py stale
```

## 内部処理

- `_internal/docs_catalog.py`
  Library / Note のスキャン、nav / index 生成、ライブラリページ末尾の管理セクション生成を担当します。
- `_internal/verify_docs.py`
  Verify ページ、Verify index、Verify nav の生成を担当します。
- `_internal/verify_data.py`
  `verify/status.json` の読み書き、ハッシュ計算、judge URL 解決など Verify 系の共通処理です。
- `bundle_header.py`
  ローカル `#include` を展開して 1 ファイルにまとめ、先頭にリポジトリの URL を入れます。エントリの `#include <...>` はそのまま残します。展開先の `#include <...>` は、同じものがすでにあれば省き、`<bits/stdc++.h>` のあとでは標準ヘッダも省きます。Verify の hash も計算します（展開先の `#include <...>` と、その前後の空行は数えません）。
- `_internal/docs_common.py`
  タイトル読取や `write_if_changed` など、docs 系の小さい共通処理です。
- `_internal/project_paths.py`
  `scripts/` 内で共有するパス定義です。

## 提出用コードの生成

利用側プロジェクトの直下に cpp-lib と main.cpp を置き、次を実行します。

```shell
./cpp-lib/scripts/combine.py
```

main.cpp を展開して submit.cpp に書き出し、クリップボードにもコピーします。

- `#include "all"` や `#include "math/all"` があると、既定で公開名がコードに登場するヘッダに絞ります（`--prune`）。個別に指定したヘッダと依存先は残します。
- 絞り込んだ結果を `g++ -std=c++20 -fsyntax-only` で検査します（コンパイラは `CXX` で変更可）。失敗したら全展開して再検査します。両方失敗した場合は出力とクリップボードを更新しません。
- 識別子の照合にはコメントや文字列も含みます。マクロやオーバーロードなどで元のコードと挙動が変わる可能性があります。全展開する場合は `--full` を指定します。`--full` または一括 include のない入力ではコンパイラを呼びません。

```shell
./cpp-lib/scripts/combine.py --full
./cpp-lib/scripts/combine.py solution.cpp -o out.cpp --no-clipboard
```
