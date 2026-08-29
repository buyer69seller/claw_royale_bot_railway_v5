# Claw Royale Railway Bot v5
Built against supplied 1.15.0 skill.
Correct document URLs: /skill.md and /references/*.md at CDN root; /openapi.yaml at CDN root.
Same-version startup skips document downloads; version changes use ETag.
One /ws/join socket becomes gameplay; ALREADY_IN_GAME stays on that socket.
agent_died.meta.youDied=true ends the run immediately.
Free dead-target fallback stays on the same socket; 1013 RESUME_TARGET_DEAD permits one controlled re-dial.
Do not run two Railway deployments for the same agent. Browser and bot are mutually exclusive drivers.
