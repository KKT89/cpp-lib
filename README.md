# cpp-lib

[![pages](https://img.shields.io/badge/pages-GitHub%20Pages-blue)](https://kkt89.github.io/cpp-lib/)

## 一括 include

初回と公開ヘッダの追加・改名・削除時に `make generate-all` を実行してください。
`make check` と `scripts/combine.py` でも自動生成します。生成したファイルは Git の管理対象外です。

コンパイラの検索パスに `include/` を追加すると、カテゴリ単位または全体をまとめて読み込めます。

```cpp
#include "math/all"  // 数学
#include "all"       // 全カテゴリ
```

## リファレンス生成方法

[Zensical](https://zensical.org/) を用いて作成しています。

### クイックスタート

```shell
$ uv sync
$ uv run scripts/docs.py serve
```

### プレビュー

pull request を作ると、GitHub Actions がその内容のサイトを `https://kkt89.github.io/cpp-lib/pr-preview/pr-<番号>/` に公開し、URL を PR にコメントします。PR を閉じると削除します。

### 開発用スクリプト

規約の検査・提出用コードの生成・検証状況の管理は [`scripts/README.md`](scripts/README.md) を参照してください。

## ライブラリ使用方法

C++20 以降を対象にしています。

### CMakeLists を使用する場合

`cpp-lib` を利用側プロジェクトの直下に配置します。

```cmake
add_library(cpplib INTERFACE)
target_include_directories(cpplib INTERFACE
    "${CMAKE_CURRENT_SOURCE_DIR}/cpp-lib/include"
)

add_executable(main main.cpp)
target_link_libraries(main PRIVATE cpplib)
```

## ライブラリの追加・編集

規約は [`AGENTS.md`](AGENTS.md) にあります。`make check` で規約を検査できます。
PR では GitHub Actions が、clang-tidy と verify のコンパイルを加えて実行します。

## Verify

ジャッジへの提出は手動です。ドキュメント生成時に、登録済みコードと依存ライブラリの変更を検出します。

### テストコードの追加

提出コードと問題情報を登録します。

```shell
uv run scripts/verify.py add main.cpp \
  --url https://judge.yosupo.jp/problem/lca \
  --title "Lowest Common Ancestor"
```

### 検証

main に push すると、stale な verify があるときは GitHub Actions が `verify/status.json` を更新する PR を作ります。AC を確認したらマージします。
