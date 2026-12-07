-- 今天煮台灣味：Supabase 資料庫設定
-- 在 Supabase 的 SQL Editor 執行一次即可

-- 1. 分享牆：暱稱、國家、料理、心得、照片網址
create table if not exists public.shares (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  nickname text not null check (char_length(nickname) between 1 and 30),
  country text,
  dish text not null,
  comment text check (char_length(comment) <= 500),
  photo_url text
);

-- 2. 使用者投稿的新食譜（組員確認後再搬進正式試算表）
create table if not exists public.new_recipes (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  name text not null,
  category text,
  difficulty int,
  minutes int,
  ingredients text,
  steps text,
  substitutes text,
  author text
);

-- 3. 開啟列層級安全（RLS）：沒有明確允許的動作一律禁止
alter table public.shares enable row level security;
alter table public.new_recipes enable row level security;

-- 4. 一般使用者（anon）可以做的事
grant select, insert on public.shares to anon;
grant insert on public.new_recipes to anon;

create policy "任何人都能看分享牆" on public.shares
  for select to anon using (true);
create policy "任何人都能新增分享" on public.shares
  for insert to anon with check (true);
create policy "任何人都能投稿食譜" on public.new_recipes
  for insert to anon with check (true);
-- 沒有 update / delete 的規則 → 使用者不能修改或刪除任何資料
-- 沒有 new_recipes 的 select 規則 → 投稿內容只有組員在 Supabase 後台看得到

-- 5. 照片空間：公開可看、只接受 jpg/png、單張最大 10MB
insert into storage.buckets (id, name, public, file_size_limit, allowed_mime_types)
values ('photos', 'photos', true, 10485760, array['image/jpeg', 'image/png'])
on conflict (id) do nothing;

create policy "任何人都能上傳料理照片" on storage.objects
  for insert to anon with check (bucket_id = 'photos');

-- ===== 功能 4b：揪蹭飯 =====
create table if not exists public.meetups (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  host text not null check (char_length(host) between 1 and 30),
  country text not null,
  city text not null,
  title text not null check (char_length(title) <= 60),
  dish text,
  place text not null,
  event_date date not null,
  event_time text not null,
  capacity int not null check (capacity between 2 and 30),
  fee_type text,
  fee_note text,
  contact text not null,
  note text check (char_length(note) <= 500)
);

create table if not exists public.meetup_joins (
  id bigint generated always as identity primary key,
  created_at timestamptz not null default now(),
  meetup_id bigint not null references public.meetups (id) on delete cascade,
  nickname text not null check (char_length(nickname) between 1 and 30),
  unique (meetup_id, nickname)  -- 同一個暱稱不能重複報名同一場
);

alter table public.meetups enable row level security;
alter table public.meetup_joins enable row level security;

grant select, insert on public.meetups to anon;
grant select, insert on public.meetup_joins to anon;

create policy "任何人都能看聚會" on public.meetups for select to anon using (true);
create policy "任何人都能發起聚會" on public.meetups for insert to anon with check (event_date >= current_date - 1);  -- 寬限一天，避免時差誤擋
create policy "任何人都能看報名名單" on public.meetup_joins for select to anon using (true);
create policy "任何人都能報名" on public.meetup_joins for insert to anon with check (true);
