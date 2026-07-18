create table if not exists public.chat_messages (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null,
  role text not null check (role in ('user', 'assistant', 'system')),
  content text not null,
  created_at timestamptz not null default now()
);

create index if not exists chat_messages_user_created_idx
  on public.chat_messages (user_id, created_at desc);

alter table public.chat_messages enable row level security;

create policy if not exists "Users can view own chat messages"
  on public.chat_messages
  for select
  using (auth.uid() = user_id);

create policy if not exists "Users can insert own chat messages"
  on public.chat_messages
  for insert
  with check (auth.uid() = user_id);
