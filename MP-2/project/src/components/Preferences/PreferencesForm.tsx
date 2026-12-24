import { useState, useEffect } from 'react';
import { MapPin, Leaf, Loader } from 'lucide-react';
import { api } from '../../lib/api';
import { useAuth } from '../../contexts/AuthContext';
import { fetchWeatherData, WeatherData } from '../../utils/weatherUtils';

export interface UserPreferences {
  location: string;
  soilType: string;
  waterType: string;
  sunlightAvailability: string;
  plantPreferences: string[];
  experienceLevel: string;
  weatherData?: WeatherData | null; // Added to optimize
  tds?: number;
  ph?: number;
  humidity?: number;
  estimatedFields?: string[];
}

interface PreferencesFormProps {
  onPreferencesSaved: (preferences: UserPreferences) => void;
}

export function PreferencesForm({ onPreferencesSaved }: PreferencesFormProps) {
  const { user } = useAuth();
  const [location, setLocation] = useState('');
  const [soilType, setSoilType] = useState('');
  const [waterType, setWaterType] = useState('Tap');
  const [sunlightAvailability, setSunlightAvailability] = useState('Full Day');
  const [plantPreferences, setPlantPreferences] = useState<string[]>([]);
  const [experienceLevel, setExperienceLevel] = useState('Beginner');
  const [weatherData, setWeatherData] = useState<WeatherData | null>(null);
  const [loading, setLoading] = useState(false);
  const [fetchingWeather, setFetchingWeather] = useState(false);
  const [locationError, setLocationError] = useState('');

  const SOIL_PH_DEFAULT: Record<string, number> = {
    Loamy: 6.6,
    Sandy: 6.2,
    Clay: 7.1,
    Silty: 6.8,
    'Well-drained': 6.7,
  };

  const WATER_TDS_DEFAULT: Record<string, number> = {
    Rainwater: 60,
    Filtered: 120,
    Tap: 250,
  };

  useEffect(() => {
    loadExistingPreferences();
  }, [user]); // loadExistingPreferences is not included as it uses user state

  const loadExistingPreferences = async () => {
    if (!user) return;

    try {
      const data = await api.getPreferences();
      if (data && data.location) {
        setLocation(data.location || '');
        setSoilType(data.soilType || '');
        setWaterType(data.waterType || 'Tap');
        setSunlightAvailability(data.sunlightAvailability || 'Full Day');
        setPlantPreferences(data.plantPreferences || []);
        setExperienceLevel(data.experienceLevel || 'Beginner');
      }
    } catch (err) {
      console.error('Error loading local preferences:', err);
    }
  };

  const handleFetchWeather = async () => {
    const trimmedLocation = location.trim();
    if (!trimmedLocation) {
      setLocationError('Enter location first to get weather.');
      return;
    }

    if (trimmedLocation.length < 3) {
      setLocationError('Please enter full city name (example: Erode), not short text like "er".');
      return;
    }

    setLocationError('');
    setFetchingWeather(true);
    const data = await fetchWeatherData(trimmedLocation);
    if (!data) {
      setLocationError('Location not recognized. Enter full city name exactly (example: Erode).');
    }
    setWeatherData(data);
    setFetchingWeather(false);
  };

  const togglePlantPreference = (preference: string) => {
    setPlantPreferences((prev) =>
      prev.includes(preference)
        ? prev.filter((p) => p !== preference)
        : [...prev, preference]
    );
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    const trimmedLocation = location.trim();
    if (trimmedLocation.length < 3) {
      setLocationError('Please enter full city name (example: Erode), not short text like "er".');
      return;
    }

    setLoading(true);

    const estimatedFields: string[] = ['humidity', 'ph', 'tds'];
    const finalHumidity = weatherData?.humidity ?? 65;
    const finalPh = SOIL_PH_DEFAULT[soilType] ?? 6.7;
    const finalTds = WATER_TDS_DEFAULT[waterType] ?? 200;

    const preferences: UserPreferences = {
      location: trimmedLocation,
      soilType,
      waterType,
      sunlightAvailability,
      plantPreferences,
      experienceLevel,
      weatherData, // Optimization: pass already fetched weather
      humidity: finalHumidity,
      ph: finalPh,
      tds: finalTds,
      estimatedFields,
    };

    console.log('Submitting preferences locally:', preferences);

    try {
      if (user) {
        // Optimistic UI move: Navigate as soon as we start saving
        onPreferencesSaved(preferences);
        
        await api.savePreferences(preferences);
      }
    } catch (err) {
      console.error('Error saving local preferences:', err);
    }

    // onPreferencesSaved already called for speed
    setLoading(false);
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-xl font-semibold text-gray-800 mb-4 flex items-center">
        <Leaf className="w-5 h-5 mr-2 text-green-600" />
        Your Preferences
      </h3>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Location (City Name)
          </label>
          <div className="flex gap-2">
            <input
              type="text"
              value={location}
              onChange={(e) => {
                setLocation(e.target.value);
                if (locationError) {
                  setLocationError('');
                }
              }}
              required
              className="flex-1 px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
              placeholder="e.g., Chennai, Mumbai, Delhi"
            />
            <button
              type="button"
              onClick={handleFetchWeather}
              disabled={!location.trim() || fetchingWeather}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors flex items-center gap-2 whitespace-nowrap"
            >
              {fetchingWeather ? (
                <>
                  <Loader className="w-4 h-4 animate-spin" />
                  Fetching...
                </>
              ) : (
                <>
                  <MapPin className="w-4 h-4" />
                  Get Weather
                </>
              )}
            </button>
          </div>
          {locationError && (
            <p className="mt-2 text-sm text-red-600">{locationError}</p>
          )}
        </div>

        {weatherData && (
          <div className="bg-blue-50 p-4 rounded-md">
            <h4 className="font-semibold text-blue-900 mb-2">Weather Data for {location}</h4>
            <div className="grid grid-cols-2 gap-2 text-sm">
              <div>Temperature: {weatherData.temperature}°C</div>
              <div>Condition: {weatherData.condition}</div>
            </div>
          </div>
        )}

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Soil Type
          </label>
          <select
            value={soilType}
            onChange={(e) => setSoilType(e.target.value)}
            required
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
          >
            <option value="">Select soil type</option>
            <option value="Loamy">Loamy (Best for most plants)</option>
            <option value="Sandy">Sandy (Well-drained)</option>
            <option value="Clay">Clay (Moisture-retaining)</option>
            <option value="Silty">Silty (Fertile and smooth)</option>
            <option value="Well-drained">Well-drained Mix</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Water Type
          </label>
          <select
            value={waterType}
            onChange={(e) => setWaterType(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
          >
            <option value="Tap">Tap Water</option>
            <option value="Filtered">Filtered Water</option>
            <option value="Rainwater">Rainwater</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Sunlight Availability
          </label>
          <select
            value={sunlightAvailability}
            onChange={(e) => setSunlightAvailability(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
          >
            <option value="Full Day">Full Day (6+ hours)</option>
            <option value="Morning">Morning Only</option>
            <option value="Afternoon">Afternoon Only</option>
            <option value="Limited">Limited (Less than 4 hours)</option>
          </select>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Plant Preferences (Select all that apply)
          </label>
          <div className="grid grid-cols-2 gap-2">
            {['Flowering', 'Medicinal', 'Edible', 'Decorative', 'Air Purifying', 'Low Maintenance'].map((pref) => (
              <label key={pref} className="flex items-center space-x-2 cursor-pointer">
                <input
                  type="checkbox"
                  checked={plantPreferences.includes(pref)}
                  onChange={() => togglePlantPreference(pref)}
                  className="rounded text-green-600 focus:ring-green-500"
                />
                <span className="text-sm text-gray-700">{pref}</span>
              </label>
            ))}
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Experience Level
          </label>
          <select
            value={experienceLevel}
            onChange={(e) => setExperienceLevel(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-green-500"
          >
            <option value="Beginner">Beginner</option>
            <option value="Intermediate">Intermediate</option>
            <option value="Expert">Expert</option>
          </select>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 focus:outline-none focus:ring-2 focus:ring-green-500 focus:ring-offset-2 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {loading ? 'Saving...' : 'Save Preferences'}
        </button>
      </form>
    </div>
  );
}
