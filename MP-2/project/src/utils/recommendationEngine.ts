export interface Plant {
  id: string | number;
  name: string;
  scientific_name: string;
  description: string;
  care_level: string;
  water_requirement: string;
  sunlight_requirement: string;
  soil_type?: string[];
  growth_rate: string;
  mature_size?: string;
  temperature_min?: number;
  temperature_max?: number;
  humidity_preference?: string;
  benefits?: string[];
  image_url: string;
  suitable_locations?: string[];
}

export interface UserPreferences {
  location: string;
  soilType: string;
  waterType: string;
  sunlightAvailability: string;
  plantPreferences: string[];
  experienceLevel: string;
  weatherData?: WeatherData | null;
}

interface SpaceAnalysis {
  spaceType: string;
  estimatedSize: string;
  lightingCondition: string;
}

interface WeatherData {
  temperature: number;
  humidity: number;
  rainfall: number;
  condition: string;
}

export interface Recommendation {
  id?: string; // Optional for database records
  plant: Plant;
  suitabilityScore: number;
  weatherCompatibility: number;
  spaceCompatibility: number;
  careCompatibility: number;
  growthPrediction: string;
  fertilizerSuggestion: string;
  careTips: string;
  factorScores?: {
    location: number;
    water: number;
    sunlight: number;
    soil: number;
    temperature: number;
    experience: number;
  };
}

export function calculateRecommendations(
  plants: Plant[],
  preferences: UserPreferences,
  spaceAnalysis: SpaceAnalysis,
  weatherData: WeatherData | null,
  backendScores?: any[]
): Recommendation[] {
  const hasPreferences = !!(preferences.plantPreferences && preferences.plantPreferences.length > 0);
  const recommendations = plants.map((plant) => {
    // ---- 1. Preference match (primary driver) ----
    const plantBenefits = ((plant.benefits as any) || []).toString().toLowerCase().split(',').map((b: string) => b.trim());
    const prefMatches = (preferences.plantPreferences || []).filter(pref =>
      plantBenefits.some((b: string) => b.includes(pref.toLowerCase()))
    ).length;
    const prefScore = !hasPreferences ? 70 : prefMatches > 0 ? Math.min(100, 80 + prefMatches * 10) : 0;

    // ---- 2. Weather (Temperature + Humidity) ----
    let weatherScore = 90;
    if (weatherData) {
      const tempScore = calculateTemperatureScore(plant, weatherData.temperature);
      const humidityScore = calculateHumidityScore(plant, weatherData.humidity);
      weatherScore = (tempScore + humidityScore) / 2;
    }

    // ---- 3. Space (Location + Size + Lighting) ----
    const spaceScore = calculateSpaceScore(plant, spaceAnalysis);

    // ---- 4. Care (Soil + Experience) ----
    const careResult = calculateCareScoreDetailed(plant, preferences);

    // ---- Weighted Total ----
    const weights = {
      preferences: 0.50,
      space: 0.25,
      weather: 0.15,
      care: 0.10
    };

    let suitabilityScore = Math.round(
      (prefScore * weights.preferences) +
      (spaceScore * weights.space) +
      (weatherScore * weights.weather) +
      (careResult.score * weights.care)
    );

    // Ensure matching plants always score 95+
    if (prefMatches > 0) {
      const minScore = prefMatches >= 3 ? 99 : prefMatches === 2 ? 97 : 95;
      suitabilityScore = Math.max(minScore, suitabilityScore);
    }
    suitabilityScore = Math.min(100, suitabilityScore);

    // Override with backend score if available (Python Weighted Scoring)
    if (backendScores) {
      const bScore = backendScores.find(s => s.plant_id == plant.id);
      if (bScore) {
        suitabilityScore = bScore.score;
      }
    }

    const growthPrediction = generateGrowthPrediction(plant, weatherData);
    const fertilizerSuggestion = generateFertilizerSuggestion(plant, preferences.soilType);
    const careTips = generateCareTips(plant, preferences, spaceAnalysis);
    const factorScores = computeFactorScores(plant, preferences, weatherData, spaceScore);

    return {
      plant,
      suitabilityScore,
      weatherCompatibility: Math.round(weatherScore),
      spaceCompatibility: Math.round(spaceScore),
      careCompatibility: Math.round(careResult.score),
      factorScores,
      growthPrediction,
      fertilizerSuggestion,
      careTips,
      preferenceMatches: prefMatches,
    };
  });

  const filteredRecommendations = hasPreferences
    ? recommendations.filter((r: any) => (r.preferenceMatches || 0) > 0)
    : recommendations;

  return filteredRecommendations
    .sort((a, b) => b.suitabilityScore - a.suitabilityScore)
    .map((r: any) => {
      const { preferenceMatches, ...rest } = r;
      return rest as Recommendation;
    });
}

function computeFactorScores(
  plant: Plant,
  preferences: UserPreferences,
  weatherData: WeatherData | null,
  spaceScore: number
): { location: number; water: number; sunlight: number; soil: number; temperature: number; experience: number } {
  // Location: directly the space suitability score
  const location = Math.round(spaceScore);

  // Water: match plant water need against rainfall/humidity context
  const waterBase: Record<string, number> = { Low: 90, Medium: 75, High: 65 };
  let water = waterBase[plant.water_requirement] ?? 75;
  if (weatherData) {
    if (plant.water_requirement === 'Low' && weatherData.rainfall > 150) water = 72;
    else if (plant.water_requirement === 'High' && weatherData.rainfall > 150) water = 95;
    else if (plant.water_requirement === 'Medium' && weatherData.rainfall > 80) water = 85;
  }

  // Sunlight: match plant requirement vs user's sunlight availability
  const sunMatrix: Record<string, Record<string, number>> = {
    'Full Sun':       { 'Full Day': 100, 'Morning Only': 60, 'Low Light': 25 },
    'Partial Sun':    { 'Full Day': 80,  'Morning Only': 95, 'Low Light': 65 },
    'Indirect Light': { 'Full Day': 65,  'Morning Only': 80, 'Low Light': 100 },
    'Low':            { 'Full Day': 50,  'Morning Only': 70, 'Low Light': 100 },
  };
  const sunRow = sunMatrix[plant.sunlight_requirement] ?? sunMatrix['Partial Sun'];
  const sunlight = sunRow[preferences.sunlightAvailability] ?? 70;

  // Soil: exact match → 100, otherwise 40
  const soil = (plant.soil_type && plant.soil_type.includes(preferences.soilType)) ? 100 : 40;

  // Temperature: use weather data if available
  const temperature = weatherData
    ? Math.round((calculateTemperatureScore(plant, weatherData.temperature) + calculateHumidityScore(plant, weatherData.humidity)) / 2)
    : 70;

  // Experience (skill): match care level vs user experience
  const expMatrix: Record<string, Record<string, number>> = {
    Easy:   { Beginner: 100, Intermediate: 100, Expert: 100 },
    Medium: { Beginner: 55,  Intermediate: 90,  Expert: 100 },
    Hard:   { Beginner: 20,  Intermediate: 65,  Expert: 100 },
  };
  const expRow = expMatrix[plant.care_level] ?? { Beginner: 70, Intermediate: 80, Expert: 90 };
  const experience = expRow[preferences.experienceLevel] ?? 70;

  return { location, water, sunlight, soil, temperature, experience };
}

function calculateCareScoreDetailed(plant: Plant, preferences: UserPreferences): { score: number } {
  let score = 40;
  
  // Soil match (10% weight equivalent)
  if (plant.soil_type && plant.soil_type.includes(preferences.soilType)) {
    score += 40;
  }

  // Experience match (5% weight equivalent)
  const experienceMap: Record<string, string[]> = {
    Beginner: ['Easy'],
    Intermediate: ['Easy', 'Medium'],
    Expert: ['Easy', 'Medium', 'Hard'],
  };
  const suitableLevels = experienceMap[preferences.experienceLevel] || [];
  if (suitableLevels.includes(plant.care_level)) {
    score += 20;
  }

  return { score: Math.max(0, Math.min(100, score)) };
}

function calculateTemperatureScore(plant: Plant, temperature: number): number {
  if (plant.temperature_min === undefined || plant.temperature_max === undefined) {
    return 70; // Default score if no temperature range defined
  }
  if (temperature >= plant.temperature_min && temperature <= plant.temperature_max) {
    return 100;
  }
  if (temperature < plant.temperature_min) {
    const diff = plant.temperature_min - temperature;
    return Math.max(0, 100 - diff * 10);
  }
  const diff = temperature - plant.temperature_max;
  return Math.max(0, 100 - diff * 10);
}

function calculateHumidityScore(plant: Plant, humidity: number): number {
  const humidityMap: Record<string, { min: number; max: number }> = {
    Low: { min: 0, max: 50 },
    Medium: { min: 40, max: 70 },
    High: { min: 60, max: 100 },
  };

  const range = humidityMap[plant.humidity_preference || 'Medium'] || humidityMap.Medium;
  if (humidity >= range.min && humidity <= range.max) {
    return 100;
  }
  if (humidity < range.min) {
    const diff = range.min - humidity;
    return Math.max(0, 100 - diff * 2);
  }
  const diff = humidity - range.max;
  return Math.max(0, 100 - diff * 2);
}

function calculateSpaceScore(plant: Plant, spaceAnalysis: SpaceAnalysis): number {
  let score = 70;

  const lightingMap: Record<string, string[]> = {
    'Full Sun': ['Bright'],
    'Partial Shade': ['Bright', 'Moderate'],
    'Full Shade': ['Moderate', 'Low'],
  };

  const compatibleLighting = lightingMap[plant.sunlight_requirement] || [];
  if (compatibleLighting.includes(spaceAnalysis.lightingCondition)) {
    score += 30;
  } else {
    score -= 20;
  }

  const sizeMap: Record<string, string[]> = {
    Small: ['Small', 'Medium', 'Large'],
    Medium: ['Medium', 'Large'],
    Large: ['Large'],
  };

  const compatibleSizes = sizeMap[plant.mature_size || 'Medium'] || [];
  if (compatibleSizes.includes(spaceAnalysis.estimatedSize)) {
    score += 20;
  } else {
    score -= 10;
  }

  return Math.max(0, Math.min(100, score));
}

function generateGrowthPrediction(plant: Plant, weatherData: WeatherData | null): string {
  const growthRates: Record<string, string> = {
    Slow: '6-12 months to establish, full maturity in 2-3 years',
    Medium: '3-6 months to establish, full maturity in 1-2 years',
    Fast: '1-3 months to establish, full maturity in 6-12 months',
  };

  let prediction = growthRates[plant.growth_rate] || growthRates.Medium;

  if (weatherData) {
    if (weatherData.temperature > 30) {
      prediction += '. Hot weather may accelerate growth with proper watering.';
    } else if (weatherData.temperature < 15) {
      prediction += '. Cool weather may slow growth temporarily.';
    }
  }

  return prediction;
}

function generateFertilizerSuggestion(plant: Plant, soilType: string): string {
  const baseSuggestion = 'Apply balanced NPK fertilizer (10-10-10) every 4-6 weeks during growing season.';

  if (plant.water_requirement === 'High') {
    return baseSuggestion + ' Use water-soluble fertilizers for better absorption.';
  }

  if (soilType === 'Sandy') {
    return baseSuggestion + ' Add organic compost to improve nutrient retention in sandy soil.';
  }

  if (soilType === 'Clay') {
    return baseSuggestion + ' Use slow-release fertilizers to avoid nutrient buildup in clay soil.';
  }

  return baseSuggestion;
}

function generateCareTips(
  plant: Plant,
  preferences: UserPreferences,
  spaceAnalysis: SpaceAnalysis
): string {
  const tips: string[] = [];

  const wateringMap: Record<string, string> = {
    Low: 'Water once every 7-10 days',
    Medium: 'Water 2-3 times per week',
    High: 'Water daily or every other day',
  };

  tips.push(wateringMap[plant.water_requirement] || 'Water as needed');

  if (spaceAnalysis.lightingCondition === 'Low' && plant.sunlight_requirement === 'Full Sun') {
    tips.push('Consider supplemental grow lights for optimal growth');
  }

  if (preferences.experienceLevel === 'Beginner') {
    tips.push('Set reminders for watering and fertilizing to establish a routine');
  }

  if (plant.care_level === 'Hard') {
    tips.push('Monitor closely for pests and diseases. Regular pruning may be required');
  }

  tips.push(`Best grown in ${(plant.soil_type || ['suitable']).join(' or ')} soil`);

  return tips.join('. ') + '.';
}
