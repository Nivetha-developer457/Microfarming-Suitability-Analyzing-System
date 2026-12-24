export interface WeatherData {
  temperature: number;
  humidity: number;
  rainfall: number;
  condition: string;
}

export interface LocationData {
  name: string;
  latitude: number;
  longitude: number;
  country?: string;
  state?: string;
}

// OpenWeatherMap API integration
const API_KEY = import.meta.env.VITE_WEATHER_API_KEY || 'demo';
const GEOCODING_API_KEY = import.meta.env.VITE_GEOCODING_API_KEY || 'demo';
const WEATHERAPI_KEY = import.meta.env.VITE_WEATHERAPI_KEY || '';

function normalizeLocationName(value: string): string {
  return value
    .toLowerCase()
    .replace(/[^a-z\s]/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function isValidManualLocationInput(value: string): boolean {
  const normalized = normalizeLocationName(value);
  return normalized.length >= 3;
}

function isExactCityMatch(userInput: string, resolvedCity: string): boolean {
  // Accept if resolved city name contains the user input (case-insensitive, normalized)
  const normalizedInput = normalizeLocationName(userInput);
  const normalizedResolved = normalizeLocationName(resolvedCity);
  return (
    normalizedInput === normalizedResolved ||
    normalizedResolved.includes(normalizedInput) ||
    normalizedInput.includes(normalizedResolved)
  );
}

function parseWeatherApiCurrent(data: any): WeatherData | null {
  if (!data?.current) {
    return null;
  }

  return {
    temperature: Math.round(Number(data.current.temp_c ?? 0)),
    humidity: Number(data.current.humidity ?? 0),
    rainfall: Number(data.current.precip_mm ?? 0),
    condition: data.current.condition?.text || 'Unknown',
  };
}

function mapOpenMeteoWeatherCode(code: number): string {
  const mapping: Record<number, string> = {
    0: 'Clear sky',
    1: 'Mainly clear',
    2: 'Partly cloudy',
    3: 'Overcast',
    45: 'Fog',
    48: 'Depositing rime fog',
    51: 'Light drizzle',
    53: 'Drizzle',
    55: 'Dense drizzle',
    56: 'Freezing drizzle',
    57: 'Dense freezing drizzle',
    61: 'Slight rain',
    63: 'Rain',
    65: 'Heavy rain',
    66: 'Freezing rain',
    67: 'Heavy freezing rain',
    71: 'Slight snow',
    73: 'Snow',
    75: 'Heavy snow',
    77: 'Snow grains',
    80: 'Rain showers',
    81: 'Rain showers',
    82: 'Heavy rain showers',
    85: 'Snow showers',
    86: 'Heavy snow showers',
    95: 'Thunderstorm',
    96: 'Thunderstorm with hail',
    99: 'Severe thunderstorm with hail',
  };

  return mapping[code] || 'Unknown';
}

async function geocodeWithOpenMeteo(locationName: string): Promise<LocationData | null> {
  try {
    const response = await fetch(
      `https://geocoding-api.open-meteo.com/v1/search?name=${encodeURIComponent(locationName)}&count=1&language=en&format=json`
    );

    if (!response.ok) {
      return null;
    }

    const data = await response.json();
    const result = data?.results?.[0];
    if (!result) {
      return null;
    }

    return {
      name: result.name,
      latitude: result.latitude,
      longitude: result.longitude,
      country: result.country,
      state: result.admin1,
    };
  } catch (error) {
    console.error('Error in Open-Meteo geocoding:', error);
    return null;
  }
}

async function fetchOpenMeteoByCoordinates(latitude: number, longitude: number): Promise<WeatherData | null> {
  try {
    const response = await fetch(
      `https://api.open-meteo.com/v1/forecast?latitude=${latitude}&longitude=${longitude}&current=temperature_2m,relative_humidity_2m,precipitation,weather_code&timezone=auto`
    );

    if (!response.ok) {
      return null;
    }

    const data = await response.json();
    const current = data?.current;
    if (!current) {
      return null;
    }

    return {
      temperature: Math.round(Number(current.temperature_2m ?? 0)),
      humidity: Number(current.relative_humidity_2m ?? 0),
      rainfall: Number(current.precipitation ?? 0),
      condition: mapOpenMeteoWeatherCode(Number(current.weather_code ?? -1)),
    };
  } catch (error) {
    console.error('Error in Open-Meteo weather:', error);
    return null;
  }
}

/**
 * Get user's current location using browser Geolocation API
 * Returns GPS coordinates which can be used for accurate weather fetching
 */
export async function getCurrentLocation(): Promise<LocationData | null> {
  return new Promise((resolve) => {
    if (!navigator.geolocation) {
      console.warn('Geolocation not supported by browser');
      resolve(null);
      return;
    }

    navigator.geolocation.getCurrentPosition(
      async (position) => {
        try {
          const { latitude, longitude } = position.coords;
          
          // Reverse geocode to get location name from coordinates
          const locationName = await reverseGeocode(latitude, longitude);
          
          if (locationName) {
            resolve({
              name: locationName,
              latitude,
              longitude,
            });
          } else {
            resolve(null);
          }
        } catch (error) {
          console.error('Error in getCurrentLocation:', error);
          resolve(null);
        }
      },
      (error) => {
        console.warn('Geolocation error:', error);
        resolve(null);
      },
      {
        timeout: 8000,
        enableHighAccuracy: false,
      }
    );
  });
}

/**
 * Convert latitude/longitude to location name using reverse geocoding
 */
async function reverseGeocode(latitude: number, longitude: number): Promise<string | null> {
  try {
    // If no API key, use a free fallback
    if (GEOCODING_API_KEY === 'demo') {
      return reverseGeocodeDemo(latitude, longitude);
    }

    const response = await fetch(
      `https://maps.googleapis.com/maps/api/geocode/json?latlng=${latitude},${longitude}&key=${GEOCODING_API_KEY}`
    );

    if (!response.ok) throw new Error('Reverse geocoding failed');

    const data = await response.json();
    if (data.results && data.results.length > 0) {
      // Extract city/locality from address components
      const result = data.results[0];
      const cityComponent = result.address_components.find(
        (component: any) => component.types.includes('locality') || component.types.includes('administrative_area_level_2')
      );
      
      if (cityComponent) {
        return cityComponent.long_name;
      }
    }
    
    return null;
  } catch (error) {
    console.error('Error in reverse geocoding:', error);
    return reverseGeocodeDemo(latitude, longitude);
  }
}

/**
 * Fallback reverse geocoding using OpenWeatherMap's reverse geocoding
 */
async function reverseGeocodeDemo(latitude: number, longitude: number): Promise<string | null> {
  try {
    const response = await fetch(
      `https://api.openweathermap.org/geo/1.0/reverse?lat=${latitude}&lon=${longitude}&limit=1&appid=${API_KEY}`
    );

    if (!response.ok) throw new Error('OpenWeatherMap reverse geocoding failed');

    const data = await response.json();
    if (data && data.length > 0) {
      return data[0].name;
    }

    return null;
  } catch (error) {
    console.error('Error in demo reverse geocode:', error);
    return null;
  }
}

/**
 * Geocode location name to coordinates
 */
export async function geocodeLocation(locationName: string): Promise<LocationData | null> {
  try {
    if (API_KEY === 'demo') {
      return null;
    }

    const response = await fetch(
      `https://api.openweathermap.org/geo/1.0/direct?q=${encodeURIComponent(locationName)}&limit=1&appid=${API_KEY}`
    );

    if (!response.ok) throw new Error('Geocoding failed');

    const data = await response.json();
    if (data && data.length > 0) {
      const result = data[0];
      return {
        name: result.name,
        latitude: result.lat,
        longitude: result.lon,
        country: result.country,
        state: result.state,
      };
    }

    return null;
  } catch (error) {
    console.error('Error in geocoding:', error);
    return null;
  }
}

export async function fetchWeatherData(location: string): Promise<WeatherData | null> {
  try {
    const trimmedLocation = location.trim();
    if (!isValidManualLocationInput(trimmedLocation)) {
      console.warn('Location input too short. Please enter full city name.');
      return null;
    }

    // Always use OpenWeatherMap for weather fetching
    if (API_KEY === 'demo') {
      console.warn('No weather API key configured. Unable to fetch live weather.');
      return null;
    }

    const response = await fetch(
      `https://api.openweathermap.org/data/2.5/weather?q=${encodeURIComponent(trimmedLocation)}&appid=${API_KEY}&units=metric`
    );

    if (!response.ok) {
      throw new Error('Weather data not available');
    }

    const data = await response.json();

    if (!data?.name || !isExactCityMatch(trimmedLocation, data.name)) {
      console.warn(`Location mismatch: input="${trimmedLocation}", resolved="${data?.name}"`);
      return null;
    }

    return {
      temperature: Math.round(data.main.temp),
      humidity: data.main.humidity,
      rainfall: data.rain?.['1h'] || 0,
      condition: data.weather[0].description,
    };
  } catch (error) {
    console.error('Error fetching weather data:', error);
    return null;
  }
}

/**
 * Fetch weather data using precise coordinates
 * More accurate than location name-based fetching
 */
export async function fetchWeatherDataByCoordinates(
  latitude: number,
  longitude: number
): Promise<WeatherData | null> {
  try {
    if (WEATHERAPI_KEY) {
      const response = await fetch(
        `https://api.weatherapi.com/v1/current.json?key=${WEATHERAPI_KEY}&q=${latitude},${longitude}&aqi=no`
      );

      if (response.ok) {
        const data = await response.json();
        const parsed = parseWeatherApiCurrent(data);
        if (parsed) {
          return parsed;
        }
      }
    }

    const openMeteoWeather = await fetchOpenMeteoByCoordinates(latitude, longitude);
    if (openMeteoWeather) {
      return openMeteoWeather;
    }

    if (API_KEY === 'demo') {
      console.warn('No weather API key configured. Unable to fetch live weather by coordinates.');
      return null;
    }

    const response = await fetch(
      `https://api.openweathermap.org/data/2.5/weather?lat=${latitude}&lon=${longitude}&appid=${API_KEY}&units=metric`
    );

    if (!response.ok) {
      throw new Error('Weather data not available');
    }

    const data = await response.json();

    return {
      temperature: Math.round(data.main.temp),
      humidity: data.main.humidity,
      rainfall: data.rain?.['1h'] || 0,
      condition: data.weather[0].description,
    };
  } catch (error) {
    console.error('Error fetching weather by coordinates:', error);
    return null;
  }
}

export function getWeatherBasedRecommendations(weatherData: WeatherData): string[] {
  const recommendations: string[] = [];

  if (weatherData.temperature > 35) {
    recommendations.push('Consider heat-tolerant plants like Aloe, Succulents, or Bougainvillea');
  } else if (weatherData.temperature < 15) {
    recommendations.push('Choose cold-resistant plants like Pansies, Snapdragons, or Winter vegetables');
  }

  if (weatherData.humidity > 80) {
    recommendations.push('High humidity - good for tropical plants like Ferns, Monstera, or Palms');
  } else if (weatherData.humidity < 40) {
    recommendations.push('Low humidity - consider drought-resistant plants like Cacti or Snake Plants');
  }

  if (weatherData.rainfall > 3) {
    recommendations.push('High rainfall - ensure good drainage. Consider Rain-loving plants like Caladium');
  } else if (weatherData.rainfall < 0.5) {
    recommendations.push('Low rainfall - choose drought-tolerant plants like Agave or Xerophytic plants');
  }

  return recommendations;
}
