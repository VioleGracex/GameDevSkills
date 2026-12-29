---
name: skill-finder
description: "Find the right skill: search all installed skills by plain words, check they load, open the skills page. Use when unsure which skill fits, or when asked \"which skill\", \"where is the skill for\"."
argument-hint: "[what you want to do]"
---

# Skill finder

Tool: `D:/UnrealProjects/_tools/skill_finder/skill_finder.py`

1. **Find:** `python D:/UnrealProjects/_tools/skill_finder/skill_finder.py find "<plain words>"`. It searches the full text of every skill. Load the best match with the Skill tool, or name it to the person as `/name`.
2. **Nothing fits:** try two other words for the same thing. Then say no skill covers it.
3. **"Show me all skills":** `... page`, then give the person `D:/UnrealProjects/_tools/skill_finder/skills.html`.

## After adding, renaming or updating a skill
1. Add or change its line in `_tools/skill_finder/short.txt`: `name | group | short description`. Put the words a person would type first. Up to 90 letters, or 260 for our own game skills.
2. Run `... apply`, `... check` (must say OK) and `... page`.

The AI's skill list has a fixed size. Long descriptions push other skills' descriptions out of it, and then nobody finds them.

## Full description (for search)
which skill, what skill, list all skills, skill search, find a skill, skills page, command list
