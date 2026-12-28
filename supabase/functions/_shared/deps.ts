// Runs on Supabase only. Tests use a local database instead.
import { createClient } from 'npm:@supabase/supabase-js@2'
import { loadConfig } from './config.ts'
import type { Deps } from './handlers.ts'
import { rowToState, type Store, type Visit } from './store.ts'

function store(): Store {
  const keys = Deno.env.get('SUPABASE_SECRET_KEYS')
  const key = (keys && JSON.parse(keys).default) || Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')
  const db = createClient(Deno.env.get('SUPABASE_URL')!, key, { auth: { persistSession: false } })
  return {
    async read() {
      const { data, error } = await db.from('status').select('*').single()
      if (error) throw error
      return rowToState(data)
    },
    async apply({ state, visitEntered, visitLeft }) {
      const { data, error } = await db.rpc('apply_report', {
        expected_version: state.version, s: state, visit_entered: visitEntered, visit_left: visitLeft,
      })
      if (error) throw error
      return data === true
    },
    async visits(limit = 20) {
      const { data, error } = await db.from('visits').select('entered_at, left_at')
        .order('entered_at', { ascending: false }).limit(limit)
      if (error) throw error
      return data as Visit[]
    },
    async change(c, now) {
      const { error } = await db.rpc('his_change', { what: c.what, at: now, until: 'until' in c ? c.until : null, yes: 'yes' in c ? c.yes : null })
      if (error) throw error
    },
  }
}

export const deps: Deps = {
  config: () => loadConfig((k) => Deno.env.get(k)),
  store,
  now: () => Math.floor(Date.now() / 1000),
}
