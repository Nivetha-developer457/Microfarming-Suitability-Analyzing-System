import { useState, useEffect } from 'react';
import { Leaf, Droplets, Sun, TrendingUp, Beaker, Heart } from 'lucide-react';
import { useAuth } from '../../contexts/AuthContext';
import { api } from '../../lib/api';
import { SuitabilityBreakdown } from './SuitabilityBreakdown';
import { SimilarPlantsList } from './SimilarPlantsList';

interface Plant {
  id: string | number;
  name: string;
  scientific_name: string;
  description: string;
  care_level: string;
  water_requirement: string;
  sunlight_requirement: string;
  image_url: string;
  growth_rate: string;
}

interface RecommendationCardProps {
  plant: Plant;
  suitabilityScore: number;
  weatherCompatibility: number;
  spaceCompatibility: number;
  careCompatibility: number;
  growthPrediction: string;
  fertilizerSuggestion: string;
  careTips: string;
  spaceAnalysisId?: string;
  isSavedInitially?: boolean;
  onSave?: () => void;
  onUnsave?: () => void;
  factorScores?: {
    location: number;
    water: number;
    sunlight: number;
    soil: number;
    temperature: number;
    experience: number;
  };
}

export function RecommendationCard({
  plant,
  suitabilityScore,
  weatherCompatibility,
  spaceCompatibility,
  careCompatibility,
  growthPrediction,
  fertilizerSuggestion,
  careTips,
  isSavedInitially = false,
  onSave,
  onUnsave,
  factorScores,
}: RecommendationCardProps) {
  const { user } = useAuth();
  const [saved, setSaved] = useState(isSavedInitially);
  const [saving, setSaving] = useState(false);
  const [showFullDetails, setShowFullDetails] = useState(false);

  // Sync state with prop updates
  useEffect(() => {
    setSaved(isSavedInitially);
  }, [isSavedInitially]);

  const getScoreColor = (score: number) => {
    if (score >= 80) return 'text-green-600';
    if (score >= 60) return 'text-yellow-600';
    return 'text-red-600';
  };

  const handleToggleSave = async () => {
    if (!user) {
      alert('❌ Please log in to save plants');
      return;
    }

    setSaving(true);
    try {
      if (saved) {
        await api.unsavePlant(plant.id);
        setSaved(false);
        if (onUnsave) onUnsave();
      } else {
        await api.savePlant(plant.id);
        setSaved(true);
        if (onSave) onSave();
        alert(`✅ ${plant.name} saved successfully!`);
      }
    } catch (error) {
      console.error('Save toggle failed:', error);
      alert('Failed to update saved plant. Please try again.');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow">
      <div className="relative h-48">
        <img
          src={plant.image_url}
          alt={plant.name}
          className="w-full h-full object-cover"
        />
        <div className="absolute top-2 right-2 bg-white rounded-full px-3 py-1 shadow-md">
          <span className={`font-bold text-lg ${getScoreColor(suitabilityScore)}`}>
            {suitabilityScore}%
          </span>
        </div>
      </div>

      <div className="p-5">
        <h3 className="text-xl font-bold text-gray-800 mb-1">{plant.name}</h3>
        <p className="text-sm text-gray-500 italic mb-3">{plant.scientific_name}</p>

        <p className="text-gray-700 text-sm mb-4">{plant.description}</p>

        <button
          onClick={() => setShowFullDetails(!showFullDetails)}
          className="w-full mb-4 py-1.5 px-3 text-green-700 text-xs font-bold hover:bg-green-50 rounded-lg transition-colors flex items-center justify-center gap-1 border border-green-100 italic"
        >
          {showFullDetails ? 'Show Less' : 'Read More Details...'}
        </button>

        {showFullDetails && (
          <div className="animate-in fade-in slide-in-from-top-1 duration-200">
            <div className="grid grid-cols-3 gap-3 mb-4">
              <div className="text-center">
                <div className={`font-semibold ${getScoreColor(weatherCompatibility)}`}>
                  {weatherCompatibility}%
                </div>
                <div className="text-xs text-gray-600">Weather</div>
              </div>
              <div className="text-center">
                <div className={`font-semibold ${getScoreColor(spaceCompatibility)}`}>
                  {spaceCompatibility}%
                </div>
                <div className="text-xs text-gray-600">Space</div>
              </div>
              <div className="text-center">
                <div className={`font-semibold ${getScoreColor(careCompatibility)}`}>
                  {careCompatibility}%
                </div>
                <div className="text-xs text-gray-600">Care</div>
              </div>
            </div>

            <div className="space-y-3 mb-4">
              <div className="flex items-start gap-2">
                <Droplets className="w-4 h-4 text-blue-600 mt-0.5 flex-shrink-0" />
                <div>
                  <span className="text-xs font-medium text-gray-700">Water:</span>
                  <span className="text-xs text-gray-600 ml-1">{plant.water_requirement}</span>
                </div>
              </div>

              <div className="flex items-start gap-2">
                <Sun className="w-4 h-4 text-yellow-600 mt-0.5 flex-shrink-0" />
                <div>
                  <span className="text-xs font-medium text-gray-700">Sunlight:</span>
                  <span className="text-xs text-gray-600 ml-1">{plant.sunlight_requirement}</span>
                </div>
              </div>

              <div className="flex items-start gap-2">
                <Leaf className="w-4 h-4 text-green-600 mt-0.5 flex-shrink-0" />
                <div>
                  <span className="text-xs font-medium text-gray-700">Care Level:</span>
                  <span className="text-xs text-gray-600 ml-1">{plant.care_level}</span>
                </div>
              </div>

              <div className="flex items-start gap-2">
                <TrendingUp className="w-4 h-4 text-purple-600 mt-0.5 flex-shrink-0" />
                <div>
                  <span className="text-xs font-medium text-gray-700">Growth:</span>
                  <span className="text-xs text-gray-600 ml-1">{growthPrediction}</span>
                </div>
              </div>

              <div className="flex items-start gap-2">
                <Beaker className="w-4 h-4 text-orange-600 mt-0.5 flex-shrink-0" />
                <div>
                  <span className="text-xs font-medium text-gray-700">Fertilizer:</span>
                  <span className="text-xs text-gray-600 ml-1">{fertilizerSuggestion}</span>
                </div>
              </div>
            </div>

            <div className="bg-green-50 p-3 rounded-md mb-4">
              <h4 className="text-sm font-semibold text-green-900 mb-1">Care Tips</h4>
              <p className="text-xs text-green-800">{careTips}</p>
            </div>

            {/* Suitability Factor Breakdown (ML Insight) */}
            <div className="mt-6 border-t border-slate-100 pt-4">
              <h4 className="text-xs font-bold text-slate-500 uppercase tracking-widest mb-3">Suitability Factors</h4>
              <SuitabilityBreakdown
                overallScore={suitabilityScore}
                factorScores={factorScores ?? {
                  location: spaceCompatibility,
                  water: weatherCompatibility,
                  sunlight: weatherCompatibility,
                  soil: (spaceCompatibility + careCompatibility) / 2,
                  temperature: weatherCompatibility,
                  experience: careCompatibility
                }}
                compact={true}
              />
            </div>

            {/* Similar Plants (KNN) */}
            <div className="mt-6 border-t border-slate-100 pt-4">
              <SimilarPlantsList plant={plant as any} allPlants={[]} />
            </div>
          </div>
        )}

        <button
          onClick={handleToggleSave}
          disabled={saving}
          className={`w-full mt-4 py-2 px-4 rounded-md focus:outline-none focus:ring-2 focus:ring-offset-2 transition-colors flex items-center justify-center gap-2 font-bold ${saved
            ? 'bg-red-50 text-red-600 hover:bg-red-100 focus:ring-red-500 border border-red-200'
            : 'bg-green-600 text-white hover:bg-green-700 focus:ring-green-500'
            }`}
        >
          <Heart className={`w-4 h-4 ${saved ? 'fill-current' : ''}`} />
          {saving ? 'Processing...' : saved ? 'Unsave Plant' : 'Save Plant'}
        </button>
      </div>
    </div>
  );
}
