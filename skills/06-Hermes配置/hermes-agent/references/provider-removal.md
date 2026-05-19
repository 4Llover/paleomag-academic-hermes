# Provider Removal — Complete Workflow

How to completely remove a provider from Hermes Agent, using `taotoken` as the running example.

## Files That Need Cleaning (in order)

| Order | File | What to remove | Notes |
|-------|------|---------------|-------|
| 1 | `~/.hermes/config.yaml` | Entire `provider_name:` block under `providers:` | Also check `model.base_url` and `model.api_key` if the provider was the primary |
| 2 | `~/.hermes/config.yaml.bak` | Same as above, or delete the bak file | Only if bak exists |
| 3 | `~/.hermes/auth.json` | Credential pool entry + `"null"` array reference | Two places: the `"custom:providername"` credential array AND its entry in `"null": [...]` |
| 4 | `~/.hermes/personal/wiki/preferences/projects.md` | Any reference in model lists | e.g. `/ taotoken(中转)` in model line |
| 5 | `~/.hermes/personal/wiki/profile/professional.md` | Any tool entry | e.g. `"taotoken 中转站（Claude/GPT 访问）"` |
| 6 | `~/.hermes/personal/wiki/profile/projects.md` | Any tool in the `tools:` array | e.g. `"taotoken 中转"` |
| 7 | `~/.hermes/personal/wiki/projects/Hermes Agent.md` | Any model table row | e.g. `| taotoken 中转 | claude-sonnet-4 | 可选 |` |
| 8 | `~/.hermes/personal/wiki/_kb_model.json` | Deep entity + edge references | Use recursive JSON walker (see script below) |

## Files to NOT Touch

- **`skills/` directory** — skill docs may reference the provider as historical troubleshooting examples. Leave them.
- **`sessions/*.json`** — immutable historical conversation records
- **`logs/*.log`** — immutable operational records

## Verification

After cleaning, run a comprehensive scan:

```bash
# Scan all config/auth/wiki YAML/JSON/MD files
grep -rl --include='*.yaml' --include='*.json' --include='*.md' "PROVIDER_NAME" \
  ~/.hermes/config.yaml \
  ~/.hermes/auth.json \
  ~/.hermes/personal/wiki/ \
  2>/dev/null

# Should return empty
```

## Deep JSON Cleanup for _kb_model.json

The knowledge base model stores entities as deeply nested JSON. A recursive walker is needed:

```python
import json

def remove_provider_references(obj, provider_name, path=""):
    """Recursively find and remove all references to a provider."""
    removed = 0
    if isinstance(obj, dict):
        keys_to_del = [k for k, v in obj.items()
                       if isinstance(v, str) and provider_name in v.lower()]
        for k in keys_to_del:
            print(f"  DELETE dict key {path}.{k}")
            del obj[k]
            removed += 1
        for k, v in list(obj.items()):
            removed += remove_provider_references(v, provider_name, f"{path}.{k}")
    elif isinstance(obj, list):
        new_list = []
        for i, item in enumerate(obj):
            if isinstance(item, dict):
                has_match = any(
                    isinstance(v, str) and provider_name in v.lower()
                    for v in item.values()
                )
                if has_match:
                    print(f"  DELETE list item {path}[{i}]")
                    removed += 1
                else:
                    new_list.append(item)
                    removed += remove_provider_references(item, provider_name, f"{path}[{i}]")
            elif isinstance(item, str) and provider_name in item.lower():
                print(f"  DELETE str {path}[{i}]: {item[:80]}")
                removed += 1
            else:
                new_list.append(item)
                removed += remove_provider_references(item, provider_name, f"{path}[{i}]")
        obj[:] = new_list
    return removed

with open("~/.hermes/personal/wiki/_kb_model.json") as f:
    data = json.load(f)

total = remove_provider_references(data, "taotoken")
print(f"Removed {total} references")

with open("~/.hermes/personal/wiki/_kb_model.json", "w") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)
```

## Post-Cleanup

After all files are cleaned, restart the Gateway for config changes to take effect:

```bash
systemctl --user restart hermes-gateway
```

## Real Case: taotoken Removal (2026-05-01)

**Scope**: 28 files scanned, 8 files modified, 0 remaining references.

**Files modified**:
- `config.yaml` — removed `taotoken:` provider block (7 models)
- `config.yaml.bak` — deleted (9.4 KB, Apr 25 backup from taotoken era)
- `auth.json` — removed 2 credential entries + pool reference
- `personal/wiki/projects/Hermes Agent.md` — removed 1 table row
- `personal/wiki/profile/projects.md` — removed 1 tool array entry
- `personal/wiki/preferences/projects.md` — cleaned model line
- `personal/wiki/profile/professional.md` — removed 1 tool entry
- `personal/wiki/_kb_model.json` — removed 1 nested entity
