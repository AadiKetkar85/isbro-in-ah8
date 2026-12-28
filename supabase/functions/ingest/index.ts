import { deps } from '../_shared/deps.ts'
import { handleIngest } from '../_shared/handlers.ts'

Deno.serve((req) => handleIngest(req, deps))
