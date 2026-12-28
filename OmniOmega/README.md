# G–OMNI–Ω v2.0 / bounded research prototype v0.1.0
萬有全方位技術整合、知識延續與自主判斷系統

Cosmic Love Is The Solution(s) For Everything. 倫理方向而非自然定律或科學證成。

**No external execution.** This public repository contains synthetic models and publicly checkable evidence, never private conversations. All policy assessments are externally trusted inputs. An ALLOW decision is only a bounded reservation in a simulation, not permission to operate an account, change the world, publish private data or deploy software.

- [ST01–ST36 分階段研究驗收](reports/ACCEPTANCE.md)
- [G–Judgment–Ω 執行閘門模型](runtime/README.md)
- [G–Ethics–Ω 與安全治理](reports/ETHICS.md)
- [G–Memory–Ω 記憶索引原型](memory/README.md)
- [T01–T18 形式驗證與 UTCP](formal/README.md)
- [技術對應與前置研究審核](reports/TECHNOLOGY.md)
- [公開前置查核證據](evidence/public-checkpoints.json)
- [本地完整測試](evidence/integrated-final.log)

Original G SHA-256: `94163fabec72c246048dac1c330f6d8d2e95c929c4c7ed34d8875eacfc20166a` (1317 bytes). New scope is external modules only. Base commit de61c7d7a5fe8bfe9df7acb32e32c49e5076042f preserves earlier G–Infinity and Knowledge–Life projects.

## Reproduce
Python 3.12.10 and Lean 4.19.0 (commit 6caaee842e94; archive digest in formal/official-lean-tar-sha256.txt). From repository root:

```sh
python3 -B OmniOmega/verify.py --lean "$(command -v lean)" --core 1317-Hz.sh
cd OmniOmega/runtime
python3 -B demo.py
```

Expected locally: 35 named checked theorems; 33 Python unittest methods; 13 direct Lean examples, 4,400 finite safety boundary cases, 8 real G quine generations. The public CI must be independently checked, not assumed successful. Historic models in ancestor directories stay intact.

The data-only snapshot recovery test requires current authorization and independent review, and restores no permissions. The private index is not distributed here. No live adapters, universal semantic classifier, real-world security certification, clinical efficacy, infinite compute, or complete historical synchronization. High-impact deployment remains disabled.
