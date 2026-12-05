-- pk
SELECT tc.table_name, tc.constraint_name, kcu.column_name
FROM information_schema.table_constraints AS tc
JOIN information_schema.key_column_usage AS kcu
USING (constraint_catalog, constraint_schema, constraint_name,
       table_catalog, table_schema, table_name)
WHERE tc.table_schema = 'public' AND tc.constraint_type = 'PRIMARY KEY'
ORDER BY tc.table_name, kcu.ordinal_position;

-- fk
SELECT child.relname AS table_name, ca.attname AS column_name,
       parent.relname AS referenced_table, pa.attname AS referenced_column,
       c.conname AS constraint_name
FROM pg_catalog.pg_constraint AS c
JOIN pg_catalog.pg_class AS child ON child.oid = c.conrelid
JOIN pg_catalog.pg_class AS parent ON parent.oid = c.confrelid
CROSS JOIN LATERAL unnest(c.conkey, c.confkey) AS k(child_attnum, parent_attnum)
JOIN pg_catalog.pg_attribute AS ca
    ON ca.attrelid = child.oid AND ca.attnum = k.child_attnum
JOIN pg_catalog.pg_attribute AS pa
    ON pa.attrelid = parent.oid AND pa.attnum = k.parent_attnum
WHERE c.contype = 'f' AND child.relnamespace = 'public'::regnamespace
ORDER BY child.relname, c.conname, ca.attnum;

-- check
SELECT conrelid::regclass AS table_name, conname AS constraint_name,
       pg_get_constraintdef(oid) AS definition, convalidated
FROM pg_catalog.pg_constraint
WHERE connamespace = 'public'::regnamespace AND contype = 'c'
ORDER BY conrelid::regclass::text, constraint_name;
