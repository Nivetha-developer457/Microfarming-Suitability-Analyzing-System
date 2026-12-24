import { createClient } from '@supabase/supabase-js';

const supabaseUrl = import.meta.env.VITE_SUPABASE_URL || 'https://placeholder.supabase.co';
const supabaseAnonKey = import.meta.env.VITE_SUPABASE_ANON_KEY || 'placeholder-key';

// App uses Flask backend as primary. Supabase is optional (fallback only).
// When env vars are not set, supabase calls will fail gracefully and localStorage fallbacks will be used.
export const supabase = createClient(supabaseUrl, supabaseAnonKey);
