# Interpret a measured optimization

A pass can become cheaper while the application slows down. Compare changes along the actual critical path and state how much headroom is available.

- Use the shipped player as well as a reduced fixture. Match each A/B route within its engine. Do not compare absolute timings of different workloads or counter scopes between engines.
- Prove that the scene loaded before timing. A floor with a running camera can return convincing low timings. Set a known visible-object or primitive floor and verify multiple captured poses. Compare a repeat reference before testing optimized variants.
- When occlusion saves GPU work, measure CPU visibility work separately. In a small repeatable scene the renderer discarded roughly half the primitives but CPU time grew more than GPU time fell. Recheck open and blocked sections, then test on the bottleneck device. Do not simply add overlapping times.
- If instancing produces the same draw count, check for existing automatic batching. Large group bounds may submit more invisible geometry. Try spatial groups before assuming larger batches are better.
- Separate lower internal resolution from output reconstruction. Compare native, bilinear and supported reconstruction modes using identical final dimensions. Include motion, thin geometry, memory, history after cuts, and the cost of the reconstruction pass. Temporal upscaling can cost more than native rendering in a light scene.
- Separate first-use time, setup and time through first completion in both run orders. Distinguish CPU submission, GPU interval, presentation cadence and physical input-to-photon latency. A frame-generation switch, faster GPU pass or hidden window proves none of the other channels.
