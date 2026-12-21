-- Run once in the Supabase SQL Editor.

create table if not exists conversations (
    id         varchar(36) primary key,
    client_id  varchar(36) not null,
    title      varchar(80) not null,
    created_at timestamptz not null
);

create table if not exists messages (
    id              integer generated always as identity primary key,
    conversation_id varchar(36) not null references conversations (id) on delete cascade,
    role            varchar(10) not null check (role in ('user', 'assistant')),
    content         text not null,
    language        varchar(40)
);

create index if not exists idx_conversations_client on conversations (client_id, created_at desc);
create index if not exists idx_messages_conversation on messages (conversation_id, id);

-- Block Supabase's public REST API. Only the backend may read these tables.
alter table conversations enable row level security;
alter table messages enable row level security;
