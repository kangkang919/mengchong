-- ============================================================
-- 萌宠档案 SQLite 建表 SQL
-- 依据《萌宠架构设计》§3.1 + PRD §8
-- 注意：外键约束在 SQLite 中需 PRAGMA foreign_keys=ON 才生效，
--       业务层已通过 service 做级联处理；此处仅声明参照关系。
-- ============================================================

-- ============ User（用户） ============
CREATE TABLE IF NOT EXISTS user (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  email         TEXT NOT NULL UNIQUE,
  password_hash TEXT,              -- 可为空：Magic Link 用户首次登录时无密码
  created_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_user_email ON user(email);

-- ============ MagicLink（邮箱链接登录） ============
CREATE TABLE IF NOT EXISTS magic_link (
  id         INTEGER PRIMARY KEY AUTOINCREMENT,
  email      TEXT NOT NULL,
  token      TEXT NOT NULL UNIQUE,
  expires_at TEXT NOT NULL,
  used       INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ml_token ON magic_link(token);

-- ============ Tag（标签） ============
CREATE TABLE IF NOT EXISTS tag (
  id          TEXT PRIMARY KEY,
  name        TEXT NOT NULL,
  category    TEXT NOT NULL CHECK(category IN ('breed','genotype','breeding_stage','knowledge_category')),
  is_preset   INTEGER NOT NULL DEFAULT 0,
  max_chars   INTEGER NOT NULL,
  user_id       INTEGER NOT NULL DEFAULT 0,
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_tag_category ON tag(category);
CREATE INDEX IF NOT EXISTS idx_tag_user ON tag(user_id);

-- ============ Bird（鹦鹉档案） ============
CREATE TABLE IF NOT EXISTS bird (
  id              TEXT PRIMARY KEY,
  name            TEXT NOT NULL,
  sex             TEXT NOT NULL CHECK(sex IN ('male','female','unknown')),
  breed_tag_id    TEXT REFERENCES tag(id),
  genotype_tag_id TEXT REFERENCES tag(id),
  ring_id         TEXT,
  birth_date_mode TEXT NOT NULL CHECK(birth_date_mode IN ('unknown','year_only','year_month','full')),
  birth_year      INTEGER,
  birth_month     INTEGER,
  birth_day       INTEGER,
  avatar_photo_id TEXT REFERENCES photo(id),
  source          TEXT,
  notes           TEXT,
  status          TEXT NOT NULL CHECK(status IN ('keeping','transferred','deceased')),
  transfer_type   TEXT CHECK(transfer_type IN ('bird_friend','friend','colleague')),
  transfer_note   TEXT,
  death_date      TEXT,
  death_cause     TEXT CHECK(death_cause IN ('illness','accident','natural')),
  death_note      TEXT,
  father_type     TEXT CHECK(father_type IN ('bird','text')),
  father_bird_id  TEXT REFERENCES bird(id),
  father_text     TEXT,
  mother_type     TEXT CHECK(mother_type IN ('bird','text')),
  mother_bird_id  TEXT REFERENCES bird(id),
  mother_text     TEXT,
  user_id         INTEGER NOT NULL DEFAULT 0,
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_bird_status ON bird(status);
CREATE INDEX IF NOT EXISTS idx_bird_user ON bird(user_id);
CREATE INDEX IF NOT EXISTS idx_bird_breed  ON bird(breed_tag_id);
CREATE INDEX IF NOT EXISTS idx_bird_father ON bird(father_bird_id);
CREATE INDEX IF NOT EXISTS idx_bird_mother ON bird(mother_bird_id);

-- ============ Photo（照片） ============
CREATE TABLE IF NOT EXISTS photo (
  id            TEXT PRIMARY KEY,
  oss_key       TEXT NOT NULL,
  thumbnail_key TEXT NOT NULL,
  original_size INTEGER,
  width         INTEGER,
  height        INTEGER,
  is_avatar     INTEGER DEFAULT 0,
  cropped_key   TEXT,
  user_id       INTEGER NOT NULL DEFAULT 0,
  created_at    TEXT NOT NULL,
  updated_at    TEXT NOT NULL
);

-- ============ BreedingEvent（繁殖事件） ============
CREATE TABLE IF NOT EXISTS breeding_event (
  id            TEXT PRIMARY KEY,
  father_bird_id TEXT NOT NULL REFERENCES bird(id),
  mother_bird_id TEXT NOT NULL REFERENCES bird(id),
  start_date    TEXT NOT NULL,
  status        TEXT NOT NULL CHECK(status IN ('active','completed','failed')),
  notes         TEXT,
  user_id       INTEGER NOT NULL DEFAULT 0,
  created_at    TEXT NOT NULL,
  updated_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_event_father ON breeding_event(father_bird_id);
CREATE INDEX IF NOT EXISTS idx_event_mother ON breeding_event(mother_bird_id);

-- ============ BreedingStage（繁殖阶段） ============
CREATE TABLE IF NOT EXISTS breeding_stage (
  id              TEXT PRIMARY KEY,
  breeding_event_id TEXT NOT NULL REFERENCES breeding_event(id),
  tag_id          TEXT NOT NULL REFERENCES tag(id),
  date            TEXT NOT NULL,
  content         TEXT,
  egg_count       INTEGER,
  hatch_count     INTEGER,
  chick_ids       TEXT,          -- JSON 数组序列化（如 '["b1","b2"]'）
  user_id         INTEGER NOT NULL DEFAULT 0,
  created_at      TEXT NOT NULL,
  updated_at      TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_stage_event ON breeding_stage(breeding_event_id);

-- ============ KnowledgeEntry（知识条目） ============
CREATE TABLE IF NOT EXISTS knowledge_entry (
  id            TEXT PRIMARY KEY,
  title         TEXT NOT NULL,
  category_tag_id TEXT NOT NULL REFERENCES tag(id),
  content       TEXT NOT NULL,   -- Markdown
  source_url    TEXT,
  user_id       INTEGER NOT NULL DEFAULT 0,
  created_at    TEXT NOT NULL,
  updated_at    TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_kb_category ON knowledge_entry(category_tag_id);

-- ============ 中间表 ============
CREATE TABLE IF NOT EXISTS bird_photo (
  bird_id     TEXT NOT NULL REFERENCES bird(id),
  photo_id    TEXT NOT NULL REFERENCES photo(id),
  role        TEXT NOT NULL CHECK(role IN ('avatar','gallery','parent')),
  parent_role TEXT CHECK(parent_role IN ('father','mother')),
  PRIMARY KEY (bird_id, photo_id, role, parent_role)
);

CREATE TABLE IF NOT EXISTS stage_photo (
  stage_id TEXT NOT NULL REFERENCES breeding_stage(id),
  photo_id TEXT NOT NULL REFERENCES photo(id),
  PRIMARY KEY (stage_id, photo_id)
);

CREATE TABLE IF NOT EXISTS knowledge_photo (
  knowledge_entry_id TEXT NOT NULL REFERENCES knowledge_entry(id),
  photo_id TEXT NOT NULL REFERENCES photo(id),
  PRIMARY KEY (knowledge_entry_id, photo_id)
);
