# 規約の検査。
#   make check   どの環境でも実行できる検査（clang-format・コンパイラ・uv が必要）
#   make ci      CI と同じ検査（加えて clang-tidy と、<bits/stdc++.h> を持つコンパイラが必要）
# コンパイラは CXX、clang のツールは CLANG_FORMAT / CLANG_TIDY で差し替える。

CLANG_FORMAT ?= clang-format
CLANG_TIDY ?= clang-tidy
CXXFLAGS := -std=c++20 -I include

HEADERS := $(shell find include -name '*.hpp' | sort)
LIBRARIES = $(HEADERS:include/%=%) $(patsubst include/%,%,$(sort $(wildcard include/all include/*/all)))
VERIFY := $(shell find verify -name '*.cpp' | sort)

CHECK := format compile conventions docs
CI := $(CHECK) tidy compile-verify

.PHONY: generate-all check ci ci-targets format tidy compile compile-verify conventions docs

check: $(CHECK)

ci: $(CI)

generate-all:
	uv run scripts/generate_all.py

# Actions で検査ごとに時間を計測する。
ci-targets:
	@echo $(CI)

# ヘッダが .clang-format と一致する
format:
	@$(CLANG_FORMAT) --dry-run -Werror $(HEADERS)

# ヘッダが include/.clang-tidy の検査を通る（clang-tidy は成功時にも進捗と件数を出すので、その行は落とす）
tidy:
	@out=$$(printf '%s\n' $(HEADERS) | xargs -P 4 -I {} $(CLANG_TIDY) --quiet {} -- $(CXXFLAGS) -Wno-pragma-once-outside-header 2>&1); status=$$?; \
		printf '%s\n' "$$out" | grep -v -e 'Processing file' -e 'warnings generated' -e '^$$'; exit $$status

# 各ヘッダを単体で include できる。
# 通常のライブラリと内部ヘッダに、サブライブラリを 1 つずつ加えて検査する。
# 各ヘッダを 2 回ずつ、2 つの翻訳単位から include してリンクできる。
compile: generate-all
	@printf '%s\n' $(LIBRARIES) | xargs -P 4 -I {} $(CXX) $(CXXFLAGS) -fsyntax-only -x c++ -include {} /dev/null
	@set -e; tmp=$$(mktemp -d); trap 'rm -rf "$$tmp"' EXIT; \
	subs=$$(uv run scripts/generate_all.py --list-subs); \
	printf '#include "check.hpp"\n#include "check.hpp"\n' > "$$tmp/a.cpp"; \
	printf '#include "check.hpp"\n#include "check.hpp"\nint main() {}\n' > "$$tmp/b.cpp"; \
	for sub in "" $$subs; do \
		printf '#include "%s"\n' all $(patsubst include/%,%,$(wildcard include/internal/*.hpp)) $$sub > "$$tmp/check.hpp"; \
		$(CXX) $(CXXFLAGS) "$$tmp/a.cpp" "$$tmp/b.cpp" -o "$$tmp/a.out"; \
	done

# verify のコードをコンパイルできる（ライブラリのテンプレートを実体化する）
compile-verify: generate-all
	@printf '%s\n' $(VERIFY) | xargs -P 4 -I {} $(CXX) $(CXXFLAGS) -I verify -I . -fsyntax-only {}

# 標準のツールが検査しない規約（配置、md の書式など）
conventions:
	uv run scripts/conventions.py

# docs を build できる（mkdocs.yml の strict により、警告でも失敗する）
docs: generate-all
	uv run scripts/docs.py build
