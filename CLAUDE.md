# Project Rules — Everfield (Godot 4 / GDScript)

## Git Workflow
- Always work exclusively on the `dev` branch. Before making any changes, check the current branch; if `dev` does not exist, create and switch to it (`git checkout -b dev`), otherwise switch to `dev` (`git checkout dev`). Never commit directly to `main`.
- Perform all commits, merges, and git actions strictly under my configured local Git `user.name` and `user.email`.
- The Git identity must always be `user.name` = `Tsotne Kareli` and `user.email` = `tsotne.kareli.1@gmail.com`. Before any commit, verify with `git config user.name` and `git config user.email`; if either differs, fix it (global and local) before committing.
- Never include `Co-Authored-By`, Claude attribution, or any mention of AI/Claude in commit messages, branch names, PR descriptions, or code comments.
- Write clean, concise, human-style commit messages.

## Code Style & Comments (GDScript)
- Keep code clean, readable, and self-explanatory using clear variable and function names.
- Write minimal comments: only add brief comments for non-obvious isometric math, tricky workarounds, or critical business/game logic.
- Do not write verbose docstrings (`##` blocks), banner headers, or line-by-line comments explaining obvious code.
- Preserve existing code formatting and structure; only modify what is requested.

## Sprites & Art Assets
- Never create or edit images directly in `assets/`. Build them in `tmp-sprites/`, show them to me, and move them into `assets/` only after I approve. Follow the `sprites` skill (`.claude/skills/sprites/SKILL.md`).
