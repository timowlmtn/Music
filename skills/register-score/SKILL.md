---
name: register-score
description: Register or update a current playable Music score in the piece folder, root catalog, and browser player. Use after creating, converting, replacing, or moving a score intended for playback.
---

# Register a playable score

1. Use the piece’s existing folder for the current edition. A lesson README can link to the piece. Keep the source, the conversion or arrangement notes, and the current edition in the piece README.
2. Add or update the piece’s row in the root README. Link the folder, piece README, and exact playable file, and document the corresponding `make` command.
3. Register the target in `PLAY_TARGETS` in the Makefile. Set its `<target>_SCORE` to the same edition and its `<target>_LABEL` to the title shown to the pianist. Reuse the established target when replacing its current edition.
4. From the repository root, run `make check-score SCORE="<repository-relative path>"`. It checks the piece notes, catalog links, and the listing consumed by the browser. Render once through the documented playback target with `PLAY_FLAGS='--no-play --midi-out /absolute/path/to/new-check.mid'` to verify that the edition plays.

Keep drafts and source-only files linked in the piece notes. Register a draft as its own player entry only when it is meant to be an independently selectable edition.
