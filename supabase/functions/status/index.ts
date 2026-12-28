import { deps } from '../_shared/deps.ts'
import { handleStatus } from '../_shared/handlers.ts'

Deno.serve((req) => handleStatus(req, deps))
