# zyvor dev

Generates once, then watches your schema and regenerates on every save.

```bash
zyvor dev
```

## Output

```text
👀 Watching .zyvor/schema.zyvor for changes...
   Press Ctrl+C to stop

✅ Generated 13 modular files in ".zyvor/generated"
  ✅ Generated: .zyvor/generated/ (modular)
  ✅ Generated: .zyvor/migrations/0001_initial.sql
  💾 Snapshot saved
```

On a schema change:

```text
🔄 Schema change detected! Regenerating...
  🔄 Schema change detected! Generated: 0002_schema_update.sql
  💾 Snapshot saved
✅ Regeneration complete
```

## What it does each cycle

1. read → lex → parse → validate
2. compare source against `migrations/snapshot.json`
3. if unchanged: `📋 Schema unchanged. Skipping.` — nothing written
4. if changed: write modular entities, regenerate initial SQL, diff against the
   old snapshot, write an auto-numbered diff migration, save the new snapshot

A 300 ms debounce absorbs the double-write some editors do on save.

## How to use it
Leave it running in one terminal. Work in another:

```bash
# terminal 1
zyvor dev

# terminal 2
zyvor migrate --apply
cargo run
```

`dev` never touches your database. It only writes files. Applying is a
separate, deliberate step.

## Errors don't kill the watcher

If you save a broken schema mid-edit, you get:

```text
❌ Regeneration failed: <error>
```

The watcher keeps running. Fix the schema, save again, and it recovers. Your
previously generated files stay on disk untouched.

## Requires init first

```text
No .zyvor/schema.zyvor found. Run 'zyvor init' first.
```