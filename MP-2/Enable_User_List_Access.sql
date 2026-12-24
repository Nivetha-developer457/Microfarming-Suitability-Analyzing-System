-- ==============================================================================
-- FIX FOR ADMIN USER LIST
-- ==============================================================================
-- By default, Supabase only allows users to see their OWN profile.
-- The Admin Panel needs to see ALL profiles.
-- Run this script in the Supabase SQL Editor to fix the "No users found" issue.
-- ==============================================================================

-- 1. Drop the old restrictive policy
DROP POLICY IF EXISTS "Users can view own profile" ON profiles;

-- 2. Create a new policy that allows EVERYONE (Admin & Users) to see the user list
CREATE POLICY "Allow public read access to profiles"
ON profiles FOR SELECT
TO anon, authenticated
USING (true);

-- 3. (Optional) Ensure the table is enabled for RLS (it should be already)
ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;
