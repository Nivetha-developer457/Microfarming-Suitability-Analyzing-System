/*
  # Plant Recommendation System Database Schema

  ## Overview
  This migration creates the complete database structure for the intelligent plant recommendation system.
  
  ## New Tables
  
  ### 1. `profiles`
  - `id` (uuid, references auth.users)
  - `username` (text, unique)
  - `email` (text)
  - `created_at` (timestamptz)
  - Stores additional user profile information
  
  ### 2. `plants`
  - `id` (uuid, primary key)
  - `name` (text) - Plant common name
  - `scientific_name` (text) - Scientific name
  - `description` (text) - Detailed description
  - `care_level` (text) - Easy, Medium, Hard
  - `water_requirement` (text) - Low, Medium, High
  - `sunlight_requirement` (text) - Full Sun, Partial Shade, Full Shade
  - `soil_type` (text[]) - Array of suitable soil types
  - `growth_rate` (text) - Slow, Medium, Fast
  - `mature_size` (text) - Small, Medium, Large
  - `temperature_min` (integer) - Minimum temperature in Celsius
  - `temperature_max` (integer) - Maximum temperature in Celsius
  - `humidity_preference` (text) - Low, Medium, High
  - `benefits` (text[]) - Array of plant benefits
  - `image_url` (text) - Plant image URL
  - `created_at` (timestamptz)
  - Master plant database with all plant information
  
  ### 3. `space_analyses`
  - `id` (uuid, primary key)
  - `user_id` (uuid, references profiles)
  - `image_url` (text) - Uploaded space image
  - `space_type` (text) - Balcony, Rooftop, Garden, Indoor
  - `estimated_size` (text) - Small, Medium, Large
  - `lighting_condition` (text) - Bright, Moderate, Low
  - `analysis_notes` (text) - AI analysis notes
  - `created_at` (timestamptz)
  - Stores uploaded space images and analysis
  
  ### 4. `user_preferences`
  - `id` (uuid, primary key)
  - `user_id` (uuid, references profiles)
  - `location` (text) - City name
  - `soil_type` (text) - Available soil type
  - `water_type` (text) - Tap, Filtered, Rainwater
  - `sunlight_availability` (text) - Full Day, Morning, Afternoon, Limited
  - `plant_preferences` (text[]) - Flowering, Medicinal, Edible, Decorative
  - `experience_level` (text) - Beginner, Intermediate, Expert
  - `created_at` (timestamptz)
  - `updated_at` (timestamptz)
  - Stores user's environmental and preference selections
  
  ### 5. `recommendations`
  - `id` (uuid, primary key)
  - `user_id` (uuid, references profiles)
  - `plant_id` (uuid, references plants)
  - `space_analysis_id` (uuid, references space_analyses)
  - `suitability_score` (integer) - Score out of 100
  - `weather_compatibility` (integer) - Weather match score
  - `space_compatibility` (integer) - Space match score
  - `care_compatibility` (integer) - Care requirement match
  - `growth_prediction` (text) - Expected growth timeline
  - `fertilizer_suggestion` (text) - Recommended fertilizers
  - `care_tips` (text) - Specific care instructions
  - `is_saved` (boolean) - User saved this recommendation
  - `created_at` (timestamptz)
  - Stores personalized plant recommendations
  
  ### 6. `plant_health_analyses`
  - `id` (uuid, primary key)
  - `user_id` (uuid, references profiles)
  - `plant_id` (uuid, references plants, nullable)
  - `image_url` (text) - Uploaded leaf image
  - `health_status` (text) - Healthy, Diseased, Pest Infestation, Nutrient Deficiency
  - `disease_detected` (text) - Disease name if detected
  - `confidence_score` (integer) - Detection confidence percentage
  - `treatment_recommendation` (text) - Recommended treatment
  - `prevention_tips` (text) - Prevention guidance
  - `created_at` (timestamptz)
  - Stores plant health detection results
  
  ### 7. `weather_cache`
  - `id` (uuid, primary key)
  - `location` (text, unique) - City name
  - `temperature` (numeric) - Current temperature
  - `humidity` (numeric) - Humidity percentage
  - `rainfall` (numeric) - Rainfall amount
  - `weather_condition` (text) - Weather description
  - `fetched_at` (timestamptz)
  - Caches weather data to reduce API calls
  
  ## Security
  - Enable RLS on all tables
  - Users can only access their own data
  - Plant library is readable by all authenticated users
  - Weather cache is readable by all authenticated users
*/

-- Create profiles table
CREATE TABLE IF NOT EXISTS profiles (
  id uuid PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
  username text UNIQUE NOT NULL,
  email text NOT NULL,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE profiles ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own profile"
  ON profiles FOR SELECT
  TO authenticated
  USING (auth.uid() = id);

CREATE POLICY "Users can update own profile"
  ON profiles FOR UPDATE
  TO authenticated
  USING (auth.uid() = id)
  WITH CHECK (auth.uid() = id);

CREATE POLICY "Users can insert own profile"
  ON profiles FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = id);

-- Create plants table (master plant database)
CREATE TABLE IF NOT EXISTS plants (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  name text NOT NULL,
  scientific_name text,
  description text,
  care_level text DEFAULT 'Medium',
  water_requirement text DEFAULT 'Medium',
  sunlight_requirement text DEFAULT 'Partial Shade',
  soil_type text[] DEFAULT ARRAY['Loamy'],
  growth_rate text DEFAULT 'Medium',
  mature_size text DEFAULT 'Medium',
  temperature_min integer DEFAULT 15,
  temperature_max integer DEFAULT 35,
  humidity_preference text DEFAULT 'Medium',
  benefits text[] DEFAULT ARRAY[]::text[],
  image_url text,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE plants ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Plants are viewable by authenticated users"
  ON plants FOR SELECT
  TO authenticated
  USING (true);

-- Create space_analyses table
CREATE TABLE IF NOT EXISTS space_analyses (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES profiles(id) ON DELETE CASCADE NOT NULL,
  image_url text NOT NULL,
  space_type text DEFAULT 'Garden',
  estimated_size text DEFAULT 'Medium',
  lighting_condition text DEFAULT 'Moderate',
  analysis_notes text,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE space_analyses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own space analyses"
  ON space_analyses FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own space analyses"
  ON space_analyses FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own space analyses"
  ON space_analyses FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own space analyses"
  ON space_analyses FOR DELETE
  TO authenticated
  USING (auth.uid() = user_id);

-- Create user_preferences table
CREATE TABLE IF NOT EXISTS user_preferences (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES profiles(id) ON DELETE CASCADE NOT NULL UNIQUE,
  location text,
  soil_type text,
  water_type text DEFAULT 'Tap',
  sunlight_availability text DEFAULT 'Full Day',
  plant_preferences text[] DEFAULT ARRAY[]::text[],
  experience_level text DEFAULT 'Beginner',
  created_at timestamptz DEFAULT now(),
  updated_at timestamptz DEFAULT now()
);

ALTER TABLE user_preferences ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own preferences"
  ON user_preferences FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own preferences"
  ON user_preferences FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own preferences"
  ON user_preferences FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

-- Create recommendations table
CREATE TABLE IF NOT EXISTS recommendations (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES profiles(id) ON DELETE CASCADE NOT NULL,
  plant_id uuid REFERENCES plants(id) ON DELETE CASCADE NOT NULL,
  space_analysis_id uuid REFERENCES space_analyses(id) ON DELETE SET NULL,
  suitability_score integer DEFAULT 0,
  weather_compatibility integer DEFAULT 0,
  space_compatibility integer DEFAULT 0,
  care_compatibility integer DEFAULT 0,
  growth_prediction text,
  fertilizer_suggestion text,
  care_tips text,
  is_saved boolean DEFAULT false,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE recommendations ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own recommendations"
  ON recommendations FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own recommendations"
  ON recommendations FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own recommendations"
  ON recommendations FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own recommendations"
  ON recommendations FOR DELETE
  TO authenticated
  USING (auth.uid() = user_id);

-- Create plant_health_analyses table
CREATE TABLE IF NOT EXISTS plant_health_analyses (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  user_id uuid REFERENCES profiles(id) ON DELETE CASCADE NOT NULL,
  plant_id uuid REFERENCES plants(id) ON DELETE SET NULL,
  image_url text NOT NULL,
  health_status text DEFAULT 'Unknown',
  disease_detected text,
  confidence_score integer DEFAULT 0,
  treatment_recommendation text,
  prevention_tips text,
  created_at timestamptz DEFAULT now()
);

ALTER TABLE plant_health_analyses ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Users can view own health analyses"
  ON plant_health_analyses FOR SELECT
  TO authenticated
  USING (auth.uid() = user_id);

CREATE POLICY "Users can insert own health analyses"
  ON plant_health_analyses FOR INSERT
  TO authenticated
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can update own health analyses"
  ON plant_health_analyses FOR UPDATE
  TO authenticated
  USING (auth.uid() = user_id)
  WITH CHECK (auth.uid() = user_id);

CREATE POLICY "Users can delete own health analyses"
  ON plant_health_analyses FOR DELETE
  TO authenticated
  USING (auth.uid() = user_id);

-- Create weather_cache table
CREATE TABLE IF NOT EXISTS weather_cache (
  id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  location text UNIQUE NOT NULL,
  temperature numeric,
  humidity numeric,
  rainfall numeric,
  weather_condition text,
  fetched_at timestamptz DEFAULT now()
);

ALTER TABLE weather_cache ENABLE ROW LEVEL SECURITY;

CREATE POLICY "Weather cache is viewable by authenticated users"
  ON weather_cache FOR SELECT
  TO authenticated
  USING (true);

-- Insert sample plants into the database
INSERT INTO plants (name, scientific_name, description, care_level, water_requirement, sunlight_requirement, soil_type, growth_rate, mature_size, temperature_min, temperature_max, humidity_preference, benefits, image_url)
VALUES
  ('Basil', 'Ocimum basilicum', 'Aromatic herb perfect for cooking and medicinal use. Grows well in warm climates.', 'Easy', 'Medium', 'Full Sun', ARRAY['Loamy', 'Sandy'], 'Fast', 'Small', 15, 35, 'Medium', ARRAY['Culinary', 'Medicinal', 'Aromatic'], 'https://images.pexels.com/photos/4750270/pexels-photo-4750270.jpeg'),
  ('Aloe Vera', 'Aloe barbadensis miller', 'Succulent plant with medicinal properties. Requires minimal water and thrives in bright light.', 'Easy', 'Low', 'Full Sun', ARRAY['Sandy', 'Well-drained'], 'Slow', 'Small', 10, 40, 'Low', ARRAY['Medicinal', 'Air Purifying', 'Low Maintenance'], 'https://images.pexels.com/photos/4750271/pexels-photo-4750271.jpeg'),
  ('Rose', 'Rosa', 'Beautiful flowering plant available in many colors. Requires regular care and pruning.', 'Medium', 'Medium', 'Full Sun', ARRAY['Loamy', 'Clay'], 'Medium', 'Medium', 5, 30, 'Medium', ARRAY['Ornamental', 'Fragrant', 'Cut Flowers'], 'https://images.pexels.com/photos/736230/pexels-photo-736230.jpeg'),
  ('Tomato', 'Solanum lycopersicum', 'Popular vegetable plant that produces juicy fruits. Needs full sun and regular watering.', 'Medium', 'High', 'Full Sun', ARRAY['Loamy', 'Rich'], 'Fast', 'Medium', 15, 35, 'Medium', ARRAY['Edible', 'Nutritious', 'Home Garden'], 'https://images.pexels.com/photos/1327838/pexels-photo-1327838.jpeg'),
  ('Snake Plant', 'Sansevieria trifasciata', 'Hardy indoor plant that purifies air and requires minimal care. Perfect for beginners.', 'Easy', 'Low', 'Partial Shade', ARRAY['Well-drained', 'Sandy'], 'Slow', 'Medium', 10, 35, 'Low', ARRAY['Air Purifying', 'Low Maintenance', 'Indoor'], 'https://images.pexels.com/photos/2123482/pexels-photo-2123482.jpeg'),
  ('Mint', 'Mentha', 'Fast-growing aromatic herb used in cooking and beverages. Can be invasive if not contained.', 'Easy', 'High', 'Partial Shade', ARRAY['Loamy', 'Moist'], 'Fast', 'Small', 10, 30, 'High', ARRAY['Culinary', 'Medicinal', 'Aromatic'], 'https://images.pexels.com/photos/3850512/pexels-photo-3850512.jpeg'),
  ('Spider Plant', 'Chlorophytum comosum', 'Popular indoor plant with arching leaves and baby plantlets. Excellent air purifier.', 'Easy', 'Medium', 'Partial Shade', ARRAY['Well-drained', 'Loamy'], 'Medium', 'Small', 15, 30, 'Medium', ARRAY['Air Purifying', 'Indoor', 'Low Maintenance'], 'https://images.pexels.com/photos/6208086/pexels-photo-6208086.jpeg'),
  ('Lavender', 'Lavandula', 'Fragrant flowering herb with calming properties. Loves full sun and well-drained soil.', 'Medium', 'Low', 'Full Sun', ARRAY['Sandy', 'Well-drained'], 'Medium', 'Small', 5, 30, 'Low', ARRAY['Aromatic', 'Medicinal', 'Ornamental'], 'https://images.pexels.com/photos/2123337/pexels-photo-2123337.jpeg'),
  ('Money Plant', 'Epipremnum aureum', 'Popular indoor vine that brings good luck. Easy to grow and propagate.', 'Easy', 'Medium', 'Partial Shade', ARRAY['Well-drained', 'Loamy'], 'Fast', 'Medium', 15, 35, 'Medium', ARRAY['Air Purifying', 'Indoor', 'Decorative'], 'https://images.pexels.com/photos/4503267/pexels-photo-4503267.jpeg'),
  ('Marigold', 'Tagetes', 'Bright flowering plant that repels pests. Perfect for garden borders and containers.', 'Easy', 'Medium', 'Full Sun', ARRAY['Loamy', 'Well-drained'], 'Fast', 'Small', 15, 35, 'Medium', ARRAY['Ornamental', 'Pest Repellent', 'Companion Plant'], 'https://images.pexels.com/photos/3827730/pexels-photo-3827730.jpeg');
