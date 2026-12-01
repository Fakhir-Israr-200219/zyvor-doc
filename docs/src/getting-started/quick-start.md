# Quick Start

Empty folder to a working database in five commands.

## 1. Scaffold

```bash
cargo init my-api && cd my-api
zyvor init
```

```text
✅ Initialized zyvor project

  📁 .zyvor/schema.zyvor   ← Edit your schema here
  📁 .zyvor/generated/     ← Entities will be generated here
  📁 .zyvor/migrations/    ← Migration SQL will be generated here
  📁 .zyvor/.env           ← Database URL (edit this)
  📁 .zyvor/config.toml    ← Advanced config
  📁 .zyvor/.gitignore     ← Protects .env from git
```

## 2. Point at your database

Edit `.zyvor/.env`:

```env
DATABASE_URL=postgres://postgres:yourpassword@localhost/my_app
```

The database `my_app` doesn't exist yet. That's fine — step 5 creates it.

## 3. Write your schema

Replace `.zyvor/schema.zyvor`:

```zyvor
model User {
    id        Int      @id @default(autoincrement())
    name      String
    email     String   @unique
    age       Int
    bio       String?  @map("user_bio")
    createdAt DateTime @default(now()) @map("created_at")

    posts Post[]
}

model Post {
    id      Int     @id @default(autoincrement())
    title   String
    content String?
    userId  Int     @map("user_id")

    user User @relation(fields: [userId], references: [id], onDelete: Cascade)
}
```

Two models, one relation, a nullable column, a mapped column name, and a
timestamp default. That covers most of what you'll use daily.

## 4. Generate

```bash
zyvor dev
```

```text
👀 Watching .zyvor/schema.zyvor for changes...
   Press Ctrl+C to stop

✅ Generated 5 modular files in ".zyvor/generated"
  ✅ Generated: .zyvor/generated/ (modular)
  ✅ Generated: .zyvor/migrations/0001_initial.sql
  💾 Snapshot saved
```

`dev` keeps running and regenerates on every save. **Leave it open** in this
terminal and use a second one for the rest.

> **Order matters:** `dev` produces the migration files. Running
> `migrate --apply` first gives you `No migration files found in
> .zyvor/migrations/. Run 'zyvor dev' first.`

## 5. Apply

In a second terminal:

```bash
zyvor migrate --apply
```

```text
🚀 Applying migrations to database...
   Database: postgres://postgres:****@localhost/my_app
📦 Creating database 'my_app'...
✅ Database 'my_app' created!
📋 Found 1 migration file(s)

📝 Applying: 0001_initial.sql
✅ 0001_initial.sql applied successfully!

Tables in database:
  📋 _zyvor_migrations
  📋 posts
  📋 users
```

Database created, tables ready, migration recorded. Run it again and it skips
everything — re-applying is free.

## 6. Use it in Rust

Add dependencies (see [Installation](./installation.md) — and pin `sqlx` to 0.8):

```toml
[dependencies]
zyvor = "0.1"
sqlx = { version = "0.8", features = ["runtime-tokio", "postgres", "chrono"] }
tokio = { version = "1", features = ["full"] }
```

`src/main.rs`:

```rust
#[path = "../.zyvor/generated/mod.rs"]
mod generated;

use generated::{Post, PostCreate, User, UserCreate, UserUpdate};
use zyvor::Entity;

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let pool = sqlx::PgPool::connect(&std::env::var("DATABASE_URL")?).await?;

    // Create
    let user = User::create(&pool, UserCreate {
        name: "Ali Khan".into(),
        email: "ali@example.com".into(),
        age: 28,
        bio: Some("Rust developer".into()),
    }).await?;

    println!("created user {}", user.id);

    // Create a related row
    let post = Post::create(&pool, PostCreate {
        title: "Hello Zyvor".into(),
        content: None,
        user_id: user.id,
    }).await?;

    // Query with a typed field
    let adults = User::find()
        .where_(User::age.gte(18))
        .order_by(User::id.desc())
        .take(20)
        .all(&pool)
        .await?;

    println!("{} adults", adults.len());

    // Eager load the relation
    let with_posts = User::find().with(User::posts).all(&pool).await?;
    println!("{} posts for {}", with_posts[0].posts.len(), with_posts[0].name);

    // Partial update
    User::update(&pool, user.id, UserUpdate {
        bio: Some(Some("Senior Rust dev".into())),
        name: None,
        email: None,
        age: None,
        created_at: None,
    }).await?;

    // Delete — cascades to posts
    let affected = User::delete(&pool, user.id).await?;
    println!("deleted {affected} user(s)");

    Ok(())
}
```

Set the env var and run:

```powershell
$env:DATABASE_URL = "postgres://postgres:yourpassword@localhost/my_app"
cargo run
```

## Three things that trip up every new user

### `id` and `createdAt` aren't in `UserCreate`

Fields with `@default(autoincrement())` or `@default(now())` are excluded — the
database fills them. But **literal defaults are not excluded**: if your schema
has `viewCount Int @default(0)`, you still pass `view_count` in `Create`.

### Nullable update fields have two `Option` layers

| You write | Meaning |
|---|---|
| `None` | leave the column alone |
| `Some(Some("x"))` | set it to `"x"` |
| `Some(None)` | set it to `NULL` |

And every field must be listed — `Update` structs don't derive `Default`, so
`..Default::default()` won't compile. Over JSON this is a non-issue: serde fills
absent fields with `None`.

### `posts` is empty unless you ask for it

```rust
User::find().all(&pool).await?;               // posts: []
User::find().with(User::posts).all(&pool)...; // posts: populated
```

Relations never load implicitly. See [Eager Loading](../api/relations.md).

## Where to go next

- [Models & Fields](../schema/models.md) — understand what your schema becomes
- [CRUD Operations](../api/crud.md) — the full operation surface
- [Axum Integration](../guides/axum.md) — turn this into a REST API
- [Known Limitations](../reference/limitations.md) — read before you commit