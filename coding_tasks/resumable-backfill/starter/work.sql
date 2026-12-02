UPDATE profiles
SET display_name = TRIM(legacy_name)
WHERE id IN (SELECT id FROM profiles ORDER BY id LIMIT :batch);
