import { readdirSync, readFileSync } from 'node:fs'
import { PGlite } from '@electric-sql/pglite'
import { rowToState, type Store, type Visit } from '../supabase/functions/_shared/store.ts'

/** Real Postgres in memory, running the real migration as Supabase's roles would see it. */
export async function localDb() {
  const db = await PGlite.create()
  await db.exec('create role anon; create role authenticated; create role service_role bypassrls;')
  const folder = new URL('../supabase/migrations/', import.meta.url)
  for (const file of readdirSync(folder).sort()) await db.exec(readFileSync(new URL(file, folder), 'utf8'))
  await db.exec('set role service_role')
  const store: Store = {
    read: async () => rowToState((await db.query<Record<string, unknown>>('select * from status')).rows[0]),
    apply: async ({ state, visitEntered, visitLeft }) =>
      (await db.query<{ ok: boolean }>('select apply_report($1, $2, $3, $4) as ok',
        [state.version, state, visitEntered, visitLeft])).rows[0].ok,
    visits: async (limit = 20) =>
      (await db.query<Visit>('select entered_at, left_at from visits order by entered_at desc limit $1', [limit])).rows,
    change: async (c, now) => {
      await db.query('select his_change($1, $2, $3, $4)', [c.what, now, 'until' in c ? c.until : null, 'yes' in c ? c.yes : null])
    },
  }
  return { db, store }
}
