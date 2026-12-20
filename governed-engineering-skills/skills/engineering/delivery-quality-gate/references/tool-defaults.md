# Default Lint and Typecheck tools

Use these only when the project does not already define its own check. A project
setting always wins over this table.

| Language | Lint | Typecheck |
|---|---|---|
| Python | `ruff check .` | `mypy .` |
| C# (.NET) | `dotnet format --verify-no-changes` | `dotnet build -p:AnalysisLevel=latest-recommended -p:EnforceCodeStyleInBuild=true` |
| C/C++ firmware | `cppcheck --enable=warning,style,performance,portability --inline-suppr <sources>` | `gcc -fsyntax-only -Wall -Wextra -Wconversion -Wshadow -Wmissing-prototypes <flags> <sources>`, using the project's own cross compiler, include paths, and defines |
| TypeScript/JavaScript | `npx eslint .` | `npx tsc --noEmit` |

For any other language, search the project for an existing linter and type
checker first. Ask the user only when nothing is found.
