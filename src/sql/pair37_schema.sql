SELECT column_name, data_type, is_nullable
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name = 'users'
  AND column_name IN ('last_name', 'first_name', 'patronymic', 'role_id')
ORDER BY ordinal_position;
