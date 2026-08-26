# Brand assets

Shared logo and banner for **both editions** of Google Drive Backup Utility —
the free, source-available core and the paid Pro edition. They live here in
`core/` so they ship with the public mirror
(`m-tech-org/google-drive-backup-utility-core`, where this path becomes
`asset/` after the `core/` prefix is stripped) and are referenced from the
private root repo as `core/asset/...`.

| File | Size | Use |
|------|------|-----|
| `logo.svg` | 256×256 | App/repo icon: an upload arrow into a cloud (back up to the cloud). Works on any background. |
| `banner.svg` | 1280×330 | README header. Generic — covers free + Pro. |

## Palette

| Token | Hex | Where |
|-------|-----|-------|
| Sky blue | `#2563EB` → `#0EA5E9` | tile gradient |
| Accent green | `#22C55E` | upload arrow, banner accent bar |
| Banner ink | `#0B1120` → `#15243D` | banner background |
| Paper | `#F8FAFC` | banner title |

## Embedding

Root repo README:

```markdown
![Google Drive Backup Utility](core/asset/banner.svg)
```

Public core repo README (path is `asset/` there):

```markdown
![Google Drive Backup Utility](asset/banner.svg)
```

The SVGs are self-contained (no external fonts or images) — GitHub renders
them inline. Rasterise with `rsvg-convert -w 1280 banner.svg > banner.png` if a
PNG is needed for a store listing or social card.

## License

Distributed with the core edition under the [Elastic License 2.0](../LICENSE);
also used by the Pro edition.
