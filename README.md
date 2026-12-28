# cpp-lib

[![pages](https://img.shields.io/badge/pages-GitHub%20Pages-blue)](https://kkt89.github.io/cpp-lib/)

## リファレンス生成方法

[Material for MkDocs](https://squidfunk.github.io/mkdocs-material/) を用いて作成しています。

### クイックスタート

```shell
$ uv sync
$ uv run mkdocs serve
```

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

規約は [`AGENTS.md`](AGENTS.md) にまとめています。

1. `include/<category>/<name>.hpp` と `docsrc/library/<category>/<name>.md` を追加・編集します。Claude Code では、追加に `/new-lib <category>/<name>`、既存の書き方へ揃える作業に `/align <category>/<name>` を使えます。
2. `uv run scripts/check.py` で規約を検査します。変更によって stale になる verify も一覧で確認できます。
3. コミットして main に push すると、ドキュメントを再デプロイします。
4. ジャッジで AC を確認し、次節の手順で verify を登録・更新します。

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

ライブラリを変更して main に push すると、stale になった verify があるとき、GitHub Actions が `verify/status.json` を更新する PR（`chore: update verify status`）を作ります。PR に並ぶ問題へ再提出し、AC を確認したらマージします。main に push があるたびに、Actions はこの PR を作り直します。

Actions が PR を作れるように、リポジトリの Settings → Actions → General → Workflow permissions で「Allow GitHub Actions to create and approve pull requests」を有効にしておきます。

PR を使わずに手元で記録するときは、AC を確認したあとに次のスクリプトを実行します。

```shell
uv run scripts/verify.py mark --all
```
