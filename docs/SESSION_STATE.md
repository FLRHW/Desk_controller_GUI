# Session state — 2026-12-04

Branch main. Implementation commit 30338ff6226874c66da821ec34cbe951e8e8514c; following documentation commit records evidence.

User-confirmed: Qt demo launches on Kubuntu, buttons seem to work. First STATUS timeout occurred with outdated firmware. Updated board returns valid DT v1 snapshot: 74.16 cm, limits 73–82 cm, presets 74/78/80 cm, encoder mode, stopped, no fault. USB enumeration and serial permissions working. 20 read-only requests: 0.55–2.91 ms, mean 2.09 ms. GUI received preset heights then disconnected on timeout. Standalone actual Transport/Controller backend passed all 600 STATUS polls at 95 ms spacing. Startup consecutive requests are suspected, not proven causal.

30338ff adds startup spacing, 10 ms post-reply guard, idle-only STATUS recovery by reopening and verifying, legacy STM32 descriptor detection, richer timeout diagnostics and disabled STOP styling. 75 ms request deadline retained. No automatic motion resume. No new firmware or hardware changes. Revision not yet executed or regression-tested. Next: pull, launch, verify sustained idle and physical touchscreen movement telemetry; offline regression tests and controlled remote movement safety validation remain pending. Local GUI path /mnt/Data/01_Engineering/01_Projects/16_Desk_controller/GUI.
