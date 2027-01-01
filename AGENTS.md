# エージェント向け作業手順書

## 基本方針

- 回答・説明は日本語で簡潔かつ丁寧に行う。
- このディレクトリは競技プログラミング用 C++ ライブラリ `cpp-lib` である。
- 既存の構成・文体・整形を優先し、勝手に別方式へ変更しない。書き方に迷ったら「手本」と同じ形にする。
- 単純な仕様に、既存の例外を救済する自動判定やフォールバックを勝手に追加しない。例外は報告に留める。
- 次は生成物なので手で編集しない（正典は `.gitignore`）。`bundled/`、`site/`、`.docs/`（配下すべて）、`docsrc/verify/`（配下すべて）、`docsrc/library/index.md`、`docsrc/note/index.md`。
- verify の追加・登録・検証はユーザー（人間）の作業である。エージェントは `verify/` 配下にファイルを作らず、stale の警告を消すために `verify/` を触ることもしない。ライブラリ追加・変更時に verify を用意する必要はなく、hpp と md だけでよい。
- 説明文では受動態を避ける。ライブラリは機能を提供する側なので、「〜される」より「〜する」「〜を返す」「〜を管理する」のように書く。

## 作業の進め方

どの作業でも、変更したら `cpp-lib` 直下で次を実行し、通るまで直す。

```shell
make check
```

- `make check` は、この文書の規約のうち機械的に判定できるものを、clang-format・コンパイラ・`scripts/conventions.py`・docs の build で検査する（内訳は `Makefile`）。
- PR では GitHub Actions が、同じ検査に clang-tidy と verify のコンパイルを加えて実行する。この 2 つを手元で実行できる環境では、`make ci` でまとめて実行する。
- docs の build は、stale / 未登録の verify を列挙する。検査の成否には含めない。

## 手本

新しく書くときも直すときも、同じ種類の手本（hpp と md の両方）を先に読み、構成・命名・コメントの量・Interface の書き方を合わせる。

| 種類 | 手本 |
| --- | --- |
| 汎用のデータ構造 | `segtree/lazy_segtree` |
| 用途別ラッパー（サブライブラリ） | `segtree/range_add_range_min` |
| alias（サブライブラリ） | `math/static_modint_998244353` |
| 関数 | `math/is_prime` |
| namespace にまとめた関数群 | `math/factorize` |

## ファイル構成

公開ライブラリは次の 2 ファイルを組にする。追加・改名・削除は両方に行う。

```text
include/<category>/<name>.hpp          実装ヘッダ
docsrc/library/<category>/<name>.md    説明ページ
```

- `<category>` は既存カテゴリに合わせる。ファイル名は `snake_case` にする。
- hpp と md の相対パスは拡張子以外一致させ、`<category>/<name>` の 2 階層ちょうどに置く。`scripts/docs.py` はこの対応をもとに、各ページへ `## Code` / `## Bundled` / `## Verify` / `## Sub Libraries` を自動挿入する。

### 内部ヘッダ

- 複数のライブラリで共有する補助処理や、単独で切り出す規模の内部実装は `include/internal/<name>.hpp` に置く。名前空間は `cpp_lib_internal` とする。小さな補助処理は従来どおり利用元のヘッダ内に置く。
- `internal` は予約カテゴリとし、対応する md は作らない。サブライブラリの親にも指定しない。
- 公開ヘッダと同じ規約・検査を適用する。利用元からは `#include "internal/<name>.hpp"` で参照する。
- Verify の対象は公開ライブラリとする。内部ヘッダも依存先として Bundled に展開し、変更検出に含める。

### サブライブラリ

親ライブラリに従属する alias / 用途別ラッパーは、md の先頭に frontmatter で親を指定する。

```markdown
---
parent: math/static_modint.hpp
---
```

- `all` と `<category>/all` はサブライブラリを含めない。必要なサブライブラリは利用側で個別に include する。通常のライブラリと内部ヘッダはサブライブラリに依存しない。
- `parent` には `include/` からの相対 hpp パスを書く。hpp 側でも親を include する。
- hpp / md は親と同じカテゴリに置く。サブライブラリでも 2 階層より深くしない。
- `parent` があると、スクリプトはそのページを親ページの `## Sub Libraries` に載せ、サブ側のページには `## Parent Library` を付ける。Library Top の一覧には、行を与えずに親の項目へリンクだけを添える。サイドバーには、そのページを開いているあいだだけ親のすぐ下に出す。verify ページでは、サブライブラリを直接 include していても親ライブラリ側へ集約する。

### インターフェースの独立ページ

基本操作はライブラリ本体の md にまとめる。個別に説明したい操作は、同じカテゴリに md だけを置き、親の公開ヘッダを指定する。

```yaml
---
library: permutation/permutation.hpp
verify: verify/atcoder/abc013_d.cpp
---
```

- `library:` には通常のライブラリを指定する。`parent:` との併用はできない。
- カテゴリと同名の公開ヘッダ（例 `permutation/permutation.hpp`）に独立ページがあるとき、Library Top のカテゴリ見出しから親ページにリンクする。親は一覧に重ねて載せず、サイドバーではカテゴリ先頭の「概要」に置く。
- Library Top と親の `## Interface Pages` に掲載する。独立ページには親へのリンクを載せ、`Code` と `Bundled` は親ページにまとめる。
- `verify:` は任意。親の Verify に登録済みのパスを空白区切りで指定する。省略すると独立ページの Verify を表示しない。
- Verify ページの Target Library は親ごとに 1 行とし、同じ問題を指定した独立ページを `親 › 操作 A・操作 B` の形で並べる。

## 汎用ライブラリの設計方針

- 汎用本体は特定の演算・用途に依存させない。単なる使用例は Markdown に書き、繰り返し使う標準用途は別の hpp / md に薄い alias / ラッパーとして切り出す。
- 用途別ライブラリは親を include し、共通の処理を重複実装しない。演算関数・補助型は `<name>_internal` namespace にまとめる。
- 公開 API は利用者の値型を扱い、区間長などの補助情報は内部で管理する。コンストラクタや操作名は可能な範囲で既存の用途別クラスに揃える（`()`、`(n)`、`(n, x)`、`(vector)` など）。
- md の概要で用途と親への依存を示す。一般的な数値型の前提や Interface と重複する説明は省き、非自明な注意だけ必要なら Notes に書く。
- 必要な用途だけ追加し、関連する標準用途を一律に増やさない。

## hpp の書き方

```cpp
#pragma once
#include <vector>

struct Example {
    // ...
};
```

- C++20 の範囲で書く。
- 先頭は必ず `#pragma once`。
- ヘッダ内で `#include <bits/stdc++.h>` や `using namespace std;` は使わない。
- 必要な標準ヘッダを明示的に include し、使わないヘッダは include しない。clang-tidy が過不足を検査するが、テンプレートの引数に依存する呼び出し（`std::min(x, y)` など）の不足は検出しない。使っている include を未使用と判定したときは、その行に `// IWYU pragma: keep` を付ける。
- 標準ライブラリ名は `std::vector` のように `std::` を付ける。
- ローカル依存は `#include "math/static_modint.hpp"` のように `include/` からの相対パスで書く。
- ヘッダ単体で include できるように、依存を利用者側に押し付けない。
- 通常のライブラリと内部ヘッダはすべて同時に、各サブライブラリはその全体と個別に、複数の翻訳単位から include できるようにする。サブライブラリ同士の名前の衝突は許容する。テンプレートでない関数・変数には `inline`（または `constexpr`）を付ける。

### C++ スタイル

`.clang-format` に従うこと。また、既存ライブラリに合わせ、以下を意識する。

- テンプレート型名は `T`, `S` など短くすることが多い。
- 構造体・クラス名は原則 `UpperCamelCase` にする。ただし、数値型として扱う `static_modint` と `dynamic_modint` は例外としている。
- `{}` は基本的に省略しない。`if` / `else` / `for` / `while` の本体が 1 文でもブロックを書く。
- ただし、単純な早期 return や境界チェックなどの短い `if` は例外として 1 行で書いてよい。
- API の仕様・計算量・制約は Markdown に書く。hpp のコメントは非自明な実装意図を簡潔に記す。
- コメントは日本語でよい。

## Markdown の書き方

通常のライブラリページは、次の形を基本にする。

````markdown
# Library Title

ライブラリの概要を 1〜2 文で説明します。

## Interface

```cpp
Example ex(n);        // n 要素で初期化
ex.add(x);            // x を追加
T ans = ex.query();   // 答えを取得
```

## Notes

- 必要なら制約や注意点を書く。
````

- 先頭は `# タイトル`。タイトルの次に空行を入れ、概要文を書く。`docs.py` は概要文（サブライブラリを除く）を Library Top の一覧にも載せるので、その段落だけで何のライブラリか分かるように書く。
- Library の説明ページでは `#` をタイトルにだけ使う。`##` は下表の順に各 1 回まで使い、不要な節は省く。節内を細分化するときは `###` 以下を使う。Note と Verify は対象外。

| 掲載順 | 見出し | 作成方法 | 内容 |
| ---: | --- | --- | --- |
| 1 | Parent Library | 自動生成 | サブライブラリと独立ページから親へのリンク |
| 2 | Interface | 手書き | 呼び出し方と計算量を示す短い C++ コード。型の別名など、概要で説明が完結する場合は省略可 |
| 3 | Template | 手書き | 利用者が演算などを書き込んで使うコードのひな形 |
| 4 | Example | 手書き | 具体的な入力や使用例 |
| 5 | Notes | 手書き | 制約・注意点・補足説明 |
| 6 | Sub Libraries | 自動生成 | 専用のヘッダを持つサブライブラリの一覧 |
| 7 | Interface Pages | 自動生成 | 同じヘッダを使う独立ページの一覧 |
| 8 | Verify | 自動生成 | 対応する検証問題 |
| 9 | Code | 自動生成 | 公開ヘッダのソース |
| 10 | Bundled | 自動生成 | 依存ヘッダを展開したコード |

- 自動生成の見出しは MD に書かない。`make check` は手書きの MD と自動生成後のページの両方で掲載順と重複を検査する。
- Interface の行末コメントは `//` の開始位置を揃える。同じコードブロック内で最も長いコード部分（コメントのない行も含める）を基準にし、その後ろに半角スペース 3 個を空けた列に置く。タブは使わない。コメントは短く、利用方法・計算量・前提を書く。
- 概要文・Notes・Interface のコメントでは受動態を避ける。
    - よい例: `整数の多重集合を管理し、XOR に関するクエリを高速に処理します。`
    - 避ける例: `整数の多重集合が管理され、XOR に関するクエリが処理されます。`
- `mkdocs.yml` は `strict: true`。リンク切れや見出し不整合などの警告でも build が失敗する。相対リンク（例: `[static_modint](static_modint.md)`）は実在するページを指す。
- 数式は `$ ... $` / `$$ ... $$`（arithmatex）、コードは ```` ```cpp ```` フェンスを使う。

## コミット

- 変更を終えて `make check` が通ったら、変更の要約、stale になる verify、メッセージ案を示し、ユーザーの承認を得てからコミットする。
- push は、ユーザーに頼まれたときだけ行う。main へは直接 push せず、ブランチを push して PR にし、CI が通ってからマージする。
- 1 コミット 1 目的にする。hpp と、対になる md の変更は同じコミットに入れる。
- メッセージは英語で `<type>(<scope>): <summary>` の 1 行にする（例: `feat(segtree): add max_right and min_left`）。理由が 1 行で伝わらない修正だけ本文を付ける。
    - `type`: `feat`（ライブラリ・機能の追加）、`fix`、`refactor`、`style`、`docs`（md・note だけの変更）、`test`（verify の追加）、`chore`、`ci`。
    - `scope`: カテゴリ名（`segtree`、`math` など）か `scripts`。複数にまたがるときは省略する。
    - `summary`: 小文字で始める命令形にし、末尾にピリオドを付けない。
