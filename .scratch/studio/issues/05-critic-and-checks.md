# 05: Critic and measured checks that can fail

**What to build:** a render is measured by script and judged by the Critic, and a bad one is stopped.

**Blocked by:** 03 One beat from script to finished clip.

**Status:** ready-for-agent

- [ ] First prove the Critic can see images: it must correctly describe test frames it has never been told about. If it can't, stop and tell the human
- [ ] The old video (`../jellyfish-stickman/out/final.mp4`) fails on findings A1, A2, V1 and P1 from `VideoReview/01-findings.md`
- [ ] A Reference Video passes
- [ ] Two retries, then the run stops and shows the failure
- [ ] No check passes merely because a file exists or code contains a word
