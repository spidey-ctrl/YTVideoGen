# Next-step command and build loop

Status: done
Blocked by: 02

## What to do
studio.short --status names the next role and its files for every stage, including build and judge. A script compares stills of passing Shots before and after a build.

## Done when
From an approved script to the animatic, each step is named by the command.

## Comments
`studio/status.py` names each step; `tests/test_status.py` walks a Story from an approved script to the animatic. `studio.judge --stills` renders out-of-date stills and, with `studio.judge`, names each passing Shot whose pictures changed. Not yet run through on a live Short: story_02 and story_03 need their full-size Voiceover made first; story_01 reads as finished, from its final approval.
